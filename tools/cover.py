"""cover.py [--by-box]: which lines of the script has the emulator shown on this build? Exit 0 when all are shown or waived.

    python -X utf8 tools/debug/view.py all --sheet --check --resume --out work/qa/dlg     the dialogue
    python -X utf8 tools/debug/view.py contest --sheet --check --resume --out work/qa/contest
    python -X utf8 tools/debug/cycle.py names skills effects                              tables no list pages through
    python -X utf8 tools/debug/swap.py                                                    messages of rare moments
    python -X utf8 tools/tour.py; python -X utf8 tools/tour.py --log                      everything else: the strings drawn
    python -X utf8 tools/cover.py

Reads those runs, writes one log per source for the skill's textcover.py (work/qa/cover/) and runs it. A dialogue line counts
when its shot is there, a cycle.py entry when it was put up and shot. A string of a menu or table counts when a scene drew
exactly its text, all lines of it; %d and %s stand for anything. Two entries with the same text count together. A shot proves
that a line was shown, the sheets that it looks right. docs/text_unshown.tsv: id<TAB>reason, for lines no console can show."""
import argparse
import collections
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools/debug")]
import ndspy.rom  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import glyphs  # noqa: E402
import script  # noqa: E402
import unpack  # noqa: E402
import view  # noqa: E402
from skill import SCRIPTS  # noqa: E402

ROM = ROOT / "build/tactics-layer_en.nds"
QA = ROOT / "work/qa"
COVER = QA / "cover"
WAIVED = ROOT / "docs/text_unshown.tsv"
VALUE = re.compile(r"%%|%-?\d*l?[sdux]")
CODE = re.compile(r"@[a-z]+\d*>")


def pattern(line):
    """A regex for the line as it is drawn."""
    line, out, at = CODE.sub("", line), "", 0
    for m in VALUE.finditer(line):
        out += re.escape(line[at:m.start()]) + ("%" if m[0] == "%%" else ".*")
        at = m.end()
    return re.compile(out + re.escape(line[at:]) + r"\s*", re.S)


def drawn(log):
    """Every line of text in a drawlog.lua log."""
    out = set()
    for m in re.finditer(r"^(?:DRAW .* |PLATE \w+ )(\w+)$", log.read_text(errors="replace"), re.M):
        text = bytes.fromhex(m[1]).decode("cp932", "replace")
        out |= {text, *text.split("\n")}
    return out


def ink(dark):
    """The dark pixels cut to the ink, as (shape, bytes)."""
    if not dark.any():
        return None
    ys, xs = np.flatnonzero(dark.any(axis=1)), np.flatnonzero(dark.any(axis=0))
    cut = dark[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    return cut.shape, cut.tobytes()


def pages(rows):
    """The stage and map names the shots of a suspended battle's page show, compared letter by letter."""
    text = glyphs.Text(unpack.files(ndspy.rom.NintendoDSRom(ROM.read_bytes()))["font/Font12.NFTR"])
    known = collections.defaultdict(list)
    for r in rows:
        if r["box"] in ("stagename", "mapname"):
            known[r["box"], ink(text.line(r["en"].encode("cp932"))[0].astype(bool))].append(r["id"])
    out = set()
    for p in (QA / "tour/run/en").glob("resume_*/f[0-9]*.png"):
        with Image.open(p) as im:
            grey = np.asarray(im.convert("L"))
        out.update(known.get(("stagename", ink(grey[60:80, 20:240] < 70)), []))
        out.update(known.get(("mapname", ink(grey[88:108, 84:246] < 70)), []))
    return out


def entries():
    """[row] of every translated entry."""
    return [r for rows in script.load().values() for r in rows if r["en"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--by-box", action="store_true", help="also count what is missing, by box")
    a = ap.parse_args()
    rows = entries()
    number = {r["id"]: i for i, r in enumerate(rows, 1)}
    shutil.rmtree(COVER, ignore_errors=True)
    COVER.mkdir(parents=True)
    strings = COVER / "strings.tsv"
    strings.write_text("".join(f"{i}\t{n:X}\n" for i, n in number.items()), encoding="utf-8")
    shown = collections.defaultdict(set)
    for run in ("dlg", "contest"):
        shown[run] = {p.stem for p in (QA / run).glob("*/*.png") if p.parent.name != "sheets" and p.stem in number}
    who = view.arguments(ndspy.rom.NintendoDSRom(ROM.read_bytes()))
    plates = {f"namelist_{int(who[i][0][-4:], 16):03d}" for i in shown["dlg"] if i in who and who[i][0]}
    shown["speakers"] = {i for i in plates if i in number}
    for run in ("cycle", "swap"):
        for log in (QA / run).glob("*/log.txt"):
            for i in re.findall(r"^TEXT (\S+)", log.read_text(errors="replace"), re.M):
                shown[f"{run}_{log.parent.name}"] |= {k for k in (i, f"{i}_name", f"{i}_desc") if k in number}
    shown["resume"] = pages(rows)
    plain, valued = collections.defaultdict(list), []
    for r in rows:
        if "scenario" not in r["box"] and r["box"] not in ("message", "choice"):
            parts = [x for x in CODE.sub("", r["en"]).split(script.NL) if x.strip()]
            if any(VALUE.search(x) for x in parts):
                valued.append((r["id"], [pattern(x) for x in parts]))
            else:
                plain[tuple(parts)].append(r["id"])
    for log in (QA / "tour/run/log").glob("*/log.txt"):
        texts = drawn(log)
        flat = {t.strip() for t in texts}
        for parts, ids in plain.items():
            if all(p.strip() in flat for p in parts):
                shown[f"tour_{log.parent.name}"].update(ids)
        for i, parts in valued:
            if all(any(p.fullmatch(t) for t in texts) for p in parts):
                shown[f"tour_{log.parent.name}"].add(i)
    for source, ids in shown.items():
        (COVER / source).mkdir()
        (COVER / source / "log.txt").write_text("".join(f"TEXT {number[i]:X}\n" for i in sorted(ids)), encoding="utf-8")
    if a.by_box:
        have = set().union(*shown.values())
        waived = {x.split("\t")[0] for x in WAIVED.read_text(encoding="utf-8").splitlines()} if WAIVED.exists() else set()
        left = collections.defaultdict(list)
        for r in rows:
            if r["id"] not in have and r["id"] not in waived:
                left[r["box"]].append(r["id"])
        for box, ids in sorted(left.items(), key=lambda x: -len(x[1])):
            print(f"{len(ids):5} {box}: {' '.join(ids[:5])}")
        return int(bool(left))
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "textcover.py"), str(COVER), str(strings), "--waive",
                           str(WAIVED)]).returncode


if __name__ == "__main__":
    sys.exit(main())
