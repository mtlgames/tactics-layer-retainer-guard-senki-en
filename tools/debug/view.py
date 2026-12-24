"""view.py ID.. [--rom ROM] [--out DIR] [--sheet]: show any script line in the game's own box, no playing.

    python -X utf8 tools/debug/view.py 005_01_068            one line (scenario_event_command, as extracted)
    python -X utf8 tools/debug/view.py 005 122 --sheet       every message and choice of those scenarios
    python -X utf8 tools/debug/view.py all --sheet --check   the whole script (18,509 lines)
    python -X utf8 tools/debug/view.py contest --sheet       what is said in contests (TALK): the same box and font, but questions,
                                                             judges and lines are drawn at random, so no tour meets them all
    python -X utf8 tools/debug/view.py --file my.tsv         your own text: id<TAB>line<TAB>line<TAB>line

Messages: one cold boot (tools/debug/view.lua) types them, with their speaker, into the message objects of story scenario 2 and
saves a state per block of 240 lines. Each block then runs from its state without a script, which draws only the frames that
are shot: fifteen times faster. So battle scripts show up in the same box as the story. Choices go through the game's own
loader, one boot per scenario. Shots: DIR/<block>/<id>.png.
--check compares each message box with its line, glyph by glyph in the built font: the right line, whole, at its place. Exit 1
lists every id that has no shot or does not match."""
import argparse
import hashlib
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import engine  # noqa: E402
import tables  # noqa: E402
import unpack  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import current, run_cmd, run_pool  # noqa: E402

BLOCK = 240  # messages per state
STEP = 48  # frames per message: A takes the last one away, A completes this one, the shot is on the last frame
ROUTE = f"4 a;6 -;4 a;{STEP - 14} -"
HOST = "story_002"  # the scenario with the most message objects (845)
BATTLES = 120  # the first battle script
TYPED = (70, 110)  # story scripts with no picture of their own: the town calls them
HOSTS = {0: "story_000", 82: "story_082_03"}  # choices: where the first event with a line doesn't open its own picture
SKIP = "0=102"  # the progress variable that makes scenario 0 ask its only question, whether to skip chapter 1
TALK = ("contestdata.intro", "judge.intro", "judge.comment", "msgJudge", "questiondata.question", "questiondata.answer1",
        "questiondata.answer2", "questiondata.answer3")
WAIT = 2400 # seconds a run may queue for one of the machine's emulator slots (emu.py) and then run


def script(rom):
    """{scenario number: [(id, opcode, [line bytes])]} in file order."""
    out = {}
    for name, d in unpack.files(rom).items():
        if name.startswith("scenario/scenario"):
            n = int(name[-7:-4])
            out[n] = [(f"{n:03d}_{e:02d}_{c:03d}", op, a[0] if op == 1 else [])
                      for e, (_, cmds) in enumerate(tables.scenario(d)) for c, (op, _, a) in enumerate(cmds) if op in (1, 2)]
    return out


def arguments(rom):
    """{message id: (arguments of the speaker command before it, arguments of the message)}, both in hex."""
    out = {}
    for name, d in unpack.files(rom).items():
        if name.startswith("scenario/scenario"):
            for e, (_, cmds) in enumerate(tables.scenario(d)):
                who = b""
                for c, (op, _, a) in enumerate(cmds):
                    who = a if op == 4 else who
                    if op == 1:
                        out[f"{name[-7:-4]}_{e:02d}_{c:03d}"] = who.hex(), a[1].hex()
    return out


def host(n, ls):
    """The warp scene that shows scenario n's first line."""
    return HOSTS.get(n) or f"story_{next(i for i, op, _ in ls if op == 1)[:6]}"


def emu(rom, out, *args):
    return [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(rom), "--out", str(out), *map(str, args)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--file")
    ap.add_argument("--rom", default=str(ROOT / "build/tactics-layer_en.nds"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/view"))
    ap.add_argument("--sheet", action="store_true", help="contact sheets of the boxes, DIR/sheets/<first id>.png")
    ap.add_argument("--check", action="store_true", help="compare every message box with its line")
    ap.add_argument("--resume", action="store_true", help="skip blocks that passed with the same text, fonts and code")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    rom = ndspy.rom.NintendoDSRom(Path(a.rom).read_bytes())
    asks = {}
    if a.file:
        rows = [l.split("\t") for l in Path(a.file).read_text(encoding="utf-8").splitlines() if l.strip()]
        talk = [(r[0], [x.encode("cp932") for x in (r[1:] + ["", ""])[:3]], "", "") for r in rows]
    elif a.ids == ["contest"]:
        import script as text
        rows = [r for rows in text.load().values() for r in rows if r["en"] and r["box"] in TALK]
        talk = [(r["id"], [x.replace("%s", "Reinaria").encode("cp932") for x in (r["en"].split(text.NL) + ["", ""])[:3]], "", "")
                for r in rows]
    else:
        if not a.ids:
            ap.error("give ids, scenario numbers, all, or --file")
        lines, args = script(rom), arguments(rom)
        wanted = [(n, *l) for n, ls in sorted(lines.items()) for l in ls
                  if "all" in a.ids or any(l[0] == w or l[0].startswith(w + "_") for w in a.ids)]
        talk = [(i, t, *args[i]) for _, i, op, t in wanted if op == 1]
        for n, i, op, _ in wanted:
            if op == 2:
                asks.setdefault(f"choice_{n:03d}", (host(n, lines[n]), []))[1].append(i)
    if long := [(i, len(x)) for i, t, *_ in talk for x in t if len(x) > 63]:
        sys.exit(f"over 63 bytes, the game cuts them: {long[:20]}")
    if not talk and not asks:
        sys.exit("no such line")
    blocks = {talk[i][0]: talk[i:i + BLOCK] for i in range(0, len(talk), BLOCK)}
    out = Path(a.out).resolve()
    ids = {**{b: [r[0] for r in rows] for b, rows in blocks.items()}, **{c: v[1] for c, v in asks.items()}}
    key = keys(rom, blocks, asks)

    fresh = [b for b in ids if not (a.resume and current(out / b / "done", key[b]))]
    for b in fresh:
        (out / b).mkdir(parents=True, exist_ok=True)
        for f in [*(out / b).glob("*.png"), out / b / "done"]:
            f.unlink(missing_ok=True)
    if todo := [b for b in fresh if b in blocks]:
        prep = out / "states"
        prep.mkdir(exist_ok=True)
        for b in todo:
            (prep / f"{b}.dst").unlink(missing_ok=True)
            (prep / f"{b}.tsv").write_text("".join("\t".join([i, *(x.hex() for x in t), who, kind]) + "\n" for i, t, who, kind in
                                                   blocks[b]), encoding="utf-8")
        rc = run_cmd(emu(a.rom, prep, "--frames", 3000, "--script", ROOT / "tools/debug/warp.lua", "--var", f"SCENE=[[{HOST}]]",
                         "--script", ROOT / "tools/debug/view.lua", "--var", f"VIEW_STATES=[[{' '.join(todo)}]]", "--var",
                         f"VIEW_DIR=[[{prep.as_posix()}/]]", "--timeout", 600), prep / "emu.log", WAIT)
        if rc or not all((prep / f"{b}.dst").exists() for b in todo):
            sys.exit(f"no states (exit {rc}): {prep / 'emu.log'}")

    def run(b):
        d = out / b
        if b in asks:
            rc = run_cmd(emu(a.rom, d, "--frames", 8000, "--script", ROOT / "tools/debug/warp.lua", "--var",
                             f"SCENE=[[{asks[b][0]}]]", "--script", ROOT / "tools/debug/view.lua", "--var", "VIEW=1", "--var",
                             "VIEW_SHOTS=1", "--var", f"VIEW_ONLY=[[{' '.join(ids[b])}]]", "--timeout", 400,
                             *(["--var", f"SETVARS=[[{SKIP}]]"] if asks[b][0] == "story_000" else [])), d / "emu.log", WAIT)
        else:
            n = len(ids[b])
            rc = run_cmd(emu(a.rom, d, "--state-in", out / "states" / f"{b}.dst", "--route-str", ";".join([ROUTE] * n), "--frames",
                             n * STEP, "--shot-every", STEP, "--timeout", 300), d / "emu.log", WAIT)
            for k, i in enumerate(ids[b], 1):
                if (f := d / f"f{k * STEP:06d}.png").exists():
                    f.replace(d / f"{i}.png")
            (out / "states" / f"{b}.dst").unlink(missing_ok=rc != 0)
        return rc or int(any(not (d / f"{i}.png").exists() for i in ids[b]) or bool(blank(d, ids[b])))

    res = run_pool(fresh, run, workers=a.workers, retries=0, cost=lambda b: len(ids[b]), key=key.get,
                   marker=lambda b: out / b / "done")
    miss = [i for b in ids for i in ids[b] if not (out / b / f"{i}.png").exists()]
    with ProcessPoolExecutor(6) as ex:
        dark = [i for found in ex.map(blank, [out / b for b in ids], ids.values()) for i in found]
    total = sum(map(len, ids.values()))
    print(f"{total - len(miss)}/{total} lines shot, {len(ids)} blocks -> {out}")
    print("\n".join(f"BLOCK {b} {r}" for b, r in res.items() if r not in ("ok", "skipped")), end="")
    if miss:
        print("MISSED", len(miss), " ".join(miss[:40]))
    if dark:
        print("NO BOX ON SCREEN", " ".join(dark[:40]))
    wrong = {}
    if a.check:
        import glyphs
        wrong = glyphs.check(rom, [(out / b / f"{r[0]}.png", r) for b, rows in blocks.items() for r in rows])
        print(f"{len(talk) - len(wrong)}/{len(talk)} boxes match their line")
        (out / "mismatch.tsv").write_text("".join(f"{i}\t{why}\n" for i, why in wrong.items()), encoding="utf-8")
        for i, why in list(wrong.items())[:40]:
            print("MISMATCH", i, why)
    if a.sheet:
        choices = set().union(*(v[1] for v in asks.values())) if asks else set()
        (out / "sheets").mkdir(exist_ok=True)
        with ProcessPoolExecutor(6) as ex:
            list(ex.map(sheets, repeat(out), ids, ids.values(), repeat(choices)))
    return int(bool(miss or dark or wrong))


def blank(d, ids):
    """Shots without a message box."""
    from PIL import Image
    box = {i: Image.open(p).convert("RGB").crop((0, 320, 256, 384)).getcolors(16384) for i in ids if (p := d / f"{i}.png").exists()}
    return [i for i, c in box.items() if c and len(c) < 4]


def sheets(out, b, ids, choices):
    """Contact sheets of a block at twice the size, each tile under its id: DIR/sheets/<first id>.png has the message boxes, 30 a
    sheet, <first id>_choice.png the whole bottom screen of the choices, 12 a sheet."""
    from PIL import Image, ImageDraw
    for kind, box, cols, most in (("", (0, 312, 256, 384), 3, 30), ("_choice", (0, 192, 256, 384), 3, 12)):
        have = [i for i in ids if (i in choices) == bool(kind) and (out / b / f"{i}.png").exists()]
        w, h = 2 * (box[2] - box[0]), 2 * (box[3] - box[1])
        for at in range(0, len(have), most):
            part = have[at:at + most]
            sheet = Image.new("RGB", ((w + 4) * cols, (h + 14) * ((len(part) + cols - 1) // cols)), "#402")
            draw = ImageDraw.Draw(sheet)
            for k, i in enumerate(part):
                x, y = k % cols * (w + 4), k // cols * (h + 14)
                draw.text((x + 2, y + 1), i, fill="white")
                im = Image.open(out / b / f"{i}.png").convert("RGB").crop(box)
                sheet.paste(im.resize((w, h), Image.NEAREST), (x, y + 13))
            sheet.save(out / "sheets" / f"{part[0]}{kind}.png")


def pool(rom):
    """(address of the string pool's table, address of its first string, [string]) of a built ROM (engine.Pool). Found by a
    string that is always in it; the table's entries point into the same section."""
    s, k = next((x, k) for x in rom.loadArm9().sections if (k := x.data.find(b"Initializing the save data")) >= 0)
    at = s.data.find((s.ramAddress + k).to_bytes(4, "little"))
    while 0 < int.from_bytes(s.data[at - 4:at], "little") - s.ramAddress < len(s.data):
        at -= 4
    first = int.from_bytes(s.data[at:at + 4], "little") - s.ramAddress
    ends = [int.from_bytes(s.data[p:p + 4], "little") - s.ramAddress for p in range(at, first, 4)]
    return s.ramAddress + at, s.ramAddress + first, [bytes(s.data[o:s.data.index(0, o)]) for o in ends]


def keys(rom, blocks, asks):
    """{block: hash of what its shots depend on}: its own lines, the fonts, the emotion marks, the plates' names and letters, our
    code and the script that shows it. The code comes from its sources: the built ARM9 also holds the string pool, which changes with every long name of
    an item and never shows in dialogue."""
    fs, strings = unpack.files(rom), pool(rom)[2]
    base = hashlib.sha1(b"".join((ROOT / p).read_bytes() for p in ("asm/hooks.s", "tools/engine.py", "fonts/latin.txt")))
    for name in sorted(n for n in fs if n.startswith(("font/", "gra/mes_efe/"))):
        base.update(fs[name])
    for name in sorted(n for n in fs if n.startswith("data/namelist")):
        for line in fs[name].split(b"\r\n"):
            if line[:1] == bytes((engine.TOKEN,)):
                line = strings[(line[1] - 0x21) * 94 + line[2] - 0x21]
            base.update(line + b"\n")
    base.update((ROOT / "tools/debug/view.lua").read_bytes() + repr((STEP, ROUTE, HOST, HOSTS, SKIP)).encode())
    out = {}
    for b, what in {**blocks, **asks}.items():
        h = base.copy()
        h.update(repr(what).encode())
        h.update(fs[f"scenario/scenario{b[-3:]}.dat"] if b in asks else b"")
        out[b] = h.hexdigest()
    return out


if __name__ == "__main__":
    sys.exit(main())
