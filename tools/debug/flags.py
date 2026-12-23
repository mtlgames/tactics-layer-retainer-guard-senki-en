"""flags.py [SCENE..] [--rom ROM]: pick the RAM flag that proves each menu scene of tools/debug/scenes.tsv is on screen.

Runs every scene named in warp.lua's SCENES table twice (contests draw their entrants at random), each run with two RAM
dumps 60 frames apart near its last frame, then
looks in the scene object for words that hold still and are small numbers in every scene of that kind, taking as many as
it needs (at most 4) to tell the scene from all others, the step before it included. Writes them all to proofs.lua and
prints "scene<TAB>flag<TAB>frames" rows for scenes.tsv with the first; "NOT TOLD FROM" names what is left over. Flags are relative (warp.lua `where`), so a rebuild that moves the
heap keeps them. Look at the proof shots before trusting new rows: a flag only repeats what the run reached."""
import argparse
import re
import struct
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import unpack  # noqa: E402
from skill import SCRIPTS  # noqa: E402

BASE, G_PTR, M_PTR = 0x02000000, 0x0207AE9C, 0x0207AEA0
SIZE = {2: 0x1718, 3: 0x7380C, 4: 0x3B2EC, 5: 0x1C558, 6: 0xEF50, 9: 0x1C7D4}  # allocated by the scene manager, 02025d6c
WINDOW, WINDOW_SIZE = 0x47A7C, 0x4690  # the story scene's open menu, and the smallest of their sizes
OBJ, WIN = 0x20000000, 0x30000000
ACTIONS = 0x50000064  # just before G: counts accepted menu actions, 0-9 and round. Only where no state field tells scenes apart
# Found by hand, the same in runs with different entrants: +0x660 is the contest's phase, +0x2f0c the score board's position
# (fixed point, -16 once it is in place)
HAND = {"contest_open": [(OBJ + 0x660, 1)], "contest_judges": [(OBJ + 0x660, 9)], "contest_scores": [(OBJ + 0x2F0C, 0xFFFFF000)]}
# The sprite tables of each scene object: attributes that flicker with the cursor, and tile places that move with the text
SPRITES = {k: range(OBJ + a, OBJ + b) for k, a, b in
           ((2, 0x600, 0x1718), (3, 0x57400, 0x59000), (4, 0x39200, 0x3B2EC), (5, 0xCD00, 0xE500))}
PROOFS = """-- Written by tools/debug/flags.py: the words that must hold for each menu scene to count as reached (relative address,
-- 32-bit value). Together they rule out every other scene of the same kind. warp.lua checks them with SCENE_FLAG.
"""


def names():
    text = (ROOT / "tools/debug/warp.lua").read_text(encoding="utf-8")
    body = text[text.index("local SCENES = {"):]
    body = body[:body.index("\n}")]
    return re.findall(r"^  (\w+) = \{.*?frames = (\d+)", body, re.M)


def run(name, frames, a):
    d = Path(a.out) / name
    d.mkdir(parents=True, exist_ok=True)
    at = [frames - 70, frames - 10]
    for f in d.glob("ram_*.bin"):
        f.unlink()
    for _ in range(2):
        r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), a.rom, "--out", str(d), "--frames",
                            str(frames), "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE=[[{name}]]",
                            "--var", f"DUMPS=[[{at[0]},{at[1]}]]", "--timeout", "150"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 0:
            break
    dumps = [d / f"ram_{f}.bin" for f in at]
    return dumps if all(p.exists() for p in dumps) else None


def words(ram):
    """(scene id, {relative address: word}) of the scene object and the story scene's window."""
    w = lambda p: struct.unpack_from("<I", ram, p - BASE)[0]  # noqa: E731
    m = w(M_PTR)
    obj, kind = w(m), w(m + 4)
    out = {ACTIONS: w(w(G_PTR) - (ACTIONS & 0xFFFFFFF))}
    parts = [(OBJ, obj, SIZE.get(kind, 0))]
    if kind == 3 and BASE <= w(obj + WINDOW) < BASE + 0x400000:
        parts.append((WIN, w(obj + WINDOW), WINDOW_SIZE))
    for tag, start, size in parts:
        vals = struct.unpack_from(f"<{size // 4}I", ram, start - BASE)
        out.update({tag + i * 4: v for i, v in enumerate(vals) if v < 256})
    return kind, {a: v for a, v in out.items() if a not in SPRITES.get(kind, ())}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--rom", default=str(unpack.ROM))
    ap.add_argument("--out", default=str(ROOT / "work/debug/flags"))
    ap.add_argument("--reuse", action="store_true", help="use the dumps already in --out")
    a = ap.parse_args()
    todo = [(n, int(f)) for n, f in names()]
    if not a.reuse:
        jobs = [(n, f, o) for o in (a.out, a.out + "/again") for n, f in todo if not a.scenes or n in a.scenes]
        with ThreadPoolExecutor(10) as ex:
            list(ex.map(lambda j: run(j[0], j[1], argparse.Namespace(rom=a.rom, out=j[2])), jobs))
    kinds, w_all, proofs = defaultdict(dict), {}, []
    for n, f in todo:
        dumps = [Path(o) / n / f"ram_{k}.bin" for o in (a.out, a.out + "/again") for k in (f - 70, f - 10)]
        if not all(p.exists() for p in dumps):
            print(f"# {n}: no dumps")
            continue
        got = [words(p.read_bytes()) for p in dumps]
        kind, last = got[-1]
        steady = len({w[ACTIONS] for _, w in got}) == 1
        w_all[n] = {ACTIONS: last.pop(ACTIONS)} if steady else {}
        kinds[kind][n] = {x: v for x, v in last.items() if all(k == kind and w.get(x) == v for k, w in got)}
    frames = dict(todo)
    for kind, scenes in sorted(kinds.items()):
        for n, mine in scenes.items():
            conds, left = [], [m for m in scenes if m != n]  # the scenes the conditions so far don't rule out
            if n in HAND:
                conds, left = HAND[n], []
            while not conds or (left and len(conds) < 4):
                best = None
                for x, v in mine.items():
                    others = {m: s.get(x) for m, s in scenes.items() if m != n}
                    same = [m for m in left if others[m] in (v, None)]  # None: moving or no small number there
                    known = [o for o in others.values() if o is not None]
                    state = max([v, *known]) < 48  # a state field is a small number in every scene
                    score = (-len(same), state, v != 0, len({v, *known}), -(x & 0xFFFFFFF))
                    if best is None or score > best[0]:
                        best = (score, x, v, same)
                if best is None or (conds and len(best[3]) == len(left)):
                    break
                conds.append(best[1:3])
                left = best[3]
            if left and ACTIONS in w_all[n]:
                conds.append((ACTIONS, w_all[n][ACTIONS]))
                left = [m for m in left if w_all[m].get(ACTIONS) == w_all[n][ACTIONS]]
            if not conds:
                print(f"{n}\t?\t{frames[n]}\t# kind {kind}: nothing holds still")
                continue
            print(f"{n}\t{conds[0][0]:08X}={conds[0][1] & 255:02X}\t{frames[n]}\t# kind {kind}, {len(conds)} conditions"
                  + (f", NOT TOLD FROM {' '.join(left)}" if left else ""))
            proofs.append(f"  {n} = {{ " + ", ".join(f"{{ 0x{x:08X}, {v} }}" for x, v in conds) + " },\n")
    (ROOT / "tools/debug/proofs.lua").write_text(PROOFS + "return {\n" + "".join(proofs) + "}\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
