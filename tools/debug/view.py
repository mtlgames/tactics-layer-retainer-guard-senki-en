"""view.py ID.. [--rom ROM] [--out DIR] [--shots] [--sheet]: show any script line in the game's own box, no playing.

    python -X utf8 tools/debug/view.py 005_01_068 --shots        one line (scenario_event_command, as extracted)
    python -X utf8 tools/debug/view.py 005 122 --shots           every message and choice of those scenarios
    python -X utf8 tools/debug/view.py all                       the whole script (18,509 lines, about 0.9 M frames)
    python -X utf8 tools/debug/view.py --file my.tsv --shots     your own text: id<TAB>line<TAB>line<TAB>line

Each block of lines is one cold boot (tools/debug/view.lua), blocks run in parallel, a stalled emulator is killed and its
block retried once. Story scenarios (0-119) go through the game's loader; battle scripts (120-193) and TYPED ones are
read from the ROM and typed into the box of battle_01. A block whose shots show no box fails too. Exit 1 lists every id the game did not draw. DIR/<block>/log.txt has the TEXT lines
textcover.py reads; with --shots the shots are DIR/<block>/<id>.png."""
import argparse
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import tables  # noqa: E402
import unpack  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd, run_pool  # noqa: E402

BLOCK = 120  # lines per cold boot
STEP, BOOT = 48, 5000  # frames per line, at most this many before the first (a run ends itself after its last line)
BATTLES = 120  # the first battle script
TYPED = (70, 110)  # story scripts with no picture of their own (the town calls them): typed in like the battle scripts
HOST = {0: "story_000", 82: "story_082_03"}  # where the first event with a line doesn't open its own picture
SKIP = "0=102"  # the progress variable that makes scenario 0 ask its only question, whether to skip chapter 1


def script(rom):
    """{scenario number: [(id, opcode, [line bytes])]} in file order."""
    out = {}
    for name, d in unpack.files(rom).items():
        if name.startswith("scenario/scenario"):
            n = int(name[-7:-4])
            out[n] = [(f"{n:03d}_{e:02d}_{c:03d}", op, a[0] if op == 1 else [])
                      for e, (_, cmds) in enumerate(tables.scenario(d)) for c, (op, _, a) in enumerate(cmds) if op in (1, 2)]
    return out


def host(n, ls):
    """The warp scene that shows scenario n's first line."""
    return HOST.get(n) or f"story_{next(i for i, op, _ in ls if op == 1)[:6]}"


def blocks(lines, wanted):
    """[(block name, scene, first, last, rows)]: rows are None for scenarios the game loads itself."""
    out, typed = [], []
    for n, ls in sorted(lines.items()):
        hit = [i for i, l in enumerate(ls) if wanted(l[0])]
        if n >= BATTLES or n in TYPED:
            typed += [ls[i] for i in hit]
            continue
        while hit:
            end = max(i for i in hit if i < hit[0] + (BLOCK if n else 1))  # 0: the question opens its answers by itself
            out.append((ls[hit[0]][0], host(n, ls), hit[0], end, None, [ls[i][0] for i in hit if i <= end]))
            hit = [i for i in hit if i > end]
    for i in range(0, len(typed), BLOCK):
        part = typed[i:i + BLOCK]
        out.append((part[0][0], "battle_01", 0, len(part) - 1, part, [l[0] for l in part]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--file")
    ap.add_argument("--rom", default=str(unpack.ROM))
    ap.add_argument("--out", default=str(ROOT / "work/qa/view"))
    ap.add_argument("--shots", action="store_true")
    ap.add_argument("--sheet", action="store_true", help="contact sheets of the bottom screens, DIR/<block>.png")
    a = ap.parse_args()
    if a.file:
        rows = [l.split("\t") for l in Path(a.file).read_text(encoding="utf-8").splitlines() if l.strip()]
        lines = {BATTLES: [(r[0], 1, [x.encode("cp932") for x in (r[1:] + ["", ""])[:3]]) for r in rows]}
        todo = blocks(lines, lambda i: True)
    else:
        lines = script(ndspy.rom.NintendoDSRom(Path(a.rom).read_bytes()))
        if not a.ids:
            ap.error("give ids, scenario numbers, all, or --file")
        todo = blocks(lines, lambda i: "all" in a.ids or any(i == w or i.startswith(w + "_") for w in a.ids))
    long = [(i, len(x)) for ls in lines.values() for i, _, t in ls for x in t if len(x) > 63]
    if long:
        sys.exit(f"over 63 bytes, the game cuts them: {long[:20]}")
    if not todo:
        sys.exit("no such line")
    jobs = {b[0]: b for b in todo}
    out = Path(a.out).resolve()

    def run(name):
        _, scene, lo, hi, rows, ids = jobs[name]
        d = out / name
        d.mkdir(parents=True, exist_ok=True)
        for f in [*d.glob("*.png"), d / "log.txt"]:
            f.unlink(missing_ok=True)
        frames = BOOT + STEP * (hi - lo + 1)
        cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), a.rom, "--out", str(d), "--frames", str(frames),
               "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE=[[{scene}]]",
               "--script", str(ROOT / "tools/debug/view.lua"), "--var", "VIEW=1", "--timeout", "120"]
        if rows:
            t = d / "lines.tsv"
            t.write_text("".join("\t".join([i, *(x.hex() for x in ls)]) + "\n" for i, _, ls in rows), encoding="utf-8")
            cmd += ["--var", f"VIEW_FILE=[[{t}]]"]
        else:
            cmd += ["--var", f"VIEW_FROM={lo}", "--var", f"VIEW_TO={hi}"]
        if scene == "story_000":
            cmd += ["--var", f"SETVARS=[[{SKIP}]]"]
        if a.shots or a.sheet:
            cmd += ["--var", "VIEW_SHOTS=1"]
        rc = run_cmd(cmd, d / "emu.log", 130)
        return rc or (1 if set(ids) - drawn(d) or blank(d) else 0)

    res = run_pool(list(jobs), run, workers=10, cost=lambda n: jobs[n][3] - jobs[n][2])
    want = [i for b in todo for i in b[5]]
    got = set().union(*(drawn(out / n) for n in jobs))
    miss = [i for i in want if i not in got]
    print(f"{len(want) - len(miss)}/{len(want)} lines drawn, {len(jobs)} blocks -> {out}")
    for n, r in res.items():
        if r not in ("ok", "skipped"):
            print("BLOCK", n, r)
    if miss:
        print("MISSED", len(miss), " ".join(miss[:40]))
    dark = [i for n in jobs for i in blank(out / n)]
    if dark:
        print("NO BOX ON SCREEN", " ".join(dark[:40]))
    if a.sheet:
        sheets(out, jobs)
    return 1 if miss or dark else 0


def blank(d):
    """Shots without a message box: the game ran the line, but nothing shows it (a script that needs a scene around it)."""
    from PIL import Image
    shots = [p for p in d.glob("*.png") if p.stem != "final"]
    box = {p.stem: Image.open(p).convert("RGB").crop((0, 320, 256, 384)).getcolors(16384) for p in shots}
    return [i for i, c in sorted(box.items()) if len(c) < 4] or ([] if shots else [f"{d.name}: no shot"])


def drawn(d):
    log = d / "log.txt"
    return {l.split()[1] for l in log.read_text(errors="replace").splitlines() if l.startswith("TEXT ")} if log.exists() else set()


def sheets(out, jobs, cols=4):
    from PIL import Image
    for n, b in jobs.items():
        ims = [Image.open(p).convert("RGB").crop((0, 192, 256, 384)) for p in (out / n / f"{i}.png" for i in b[5]) if p.exists()]
        if ims:
            sheet = Image.new("RGB", (256 * cols, 192 * ((len(ims) + cols - 1) // cols)))
            for k, im in enumerate(ims):
                sheet.paste(im, (k % cols * 256, k // cols * 192))
            sheet.save(out / f"{n}.png")


if __name__ == "__main__":
    sys.exit(main())
