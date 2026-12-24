"""textboxes.py: the width gate. Every string has a measured box, and every English line fits it.

    python -X utf8 tools/textboxes.py            exit 0 when all is well (phase 5's check; tools/batches.py uses problems())

docs/boxes.tsv has one row per box: name, wrap ("px": this tool owns the width), widest line in pixels, a shot of the box
with real text in it, and a note that names the font, the number of lines and how the width was measured. This tool
- writes work/text.tsv (id, box, Japanese, English; codes removed) and runs the skill's boxes.py on it: every box has a row
  and a shot;
- checks that every English line is within its box, counted in the pixels of the built font, with the values the game puts in
  (names, numbers) at their widest;
- checks the original Japanese the same way. A Japanese line past its box means the measure is wrong or the game wraps by
  itself; the known ones are in JP_OVER with the reason."""
import re
import subprocess
import sys
from pathlib import Path

import ndspy.rom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nftr
import script
import unpack
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
BOXES = ROOT / "docs" / "boxes.tsv"
TEXT = ROOT / "work" / "text.tsv"
CODE = re.compile(r"@[a-z]+\d*>")
VALUE = re.compile(r"%[-+0-9.]*[a-zA-Z]")
# Widest value the game puts in, in pixels of Font12. The hero has 8 letters and the team 10, counted at 6 pixels a letter:
# a name of eight Ws would still run over. A unit's or item's name: the widest line its own box allows.
HERO, TEAM, NAME, NUMBER = 48, 60, 82, 18
VALUE_FROM = {"msgStatus.effect": "msgPursuit1", "msgStatus.special": "msgPursuit2", "msgStatus.shape": "msgRange",
              "msgMission": "stage.goal"}  # %s here
JP_OVER = {  # id: why its Japanese may be wider than the box. Seen in the original with view.py
    "arm9_0205d708": "ends in seven blanks",
    "msgDialog_006": "fills the band to the edges of the screen",
    "033_01_207": "runs off the screen in the original with the hero's name in it",
    **dict.fromkeys(("004_06_306", "005_04_135", "007_01_146", "008_08_047", "009_06_058", "011_01_128", "013_10_016",
                     "018_07_335", "019_04_080", "020_04_165", "020_04_401", "182_03_015"),
                    "17 letters: the last one touches the edge of the screen in the original")}
WIDER = {  # id: pixels its English may take, where a string never shows in the narrowest place of its box
    "weapondata_095_name": 100,  # an enemy's weapon: the status screen only (x 156 to the edge), no shop and no bag
}


def boxes():
    """{box: (pixels, lines, font size, shot)} of docs/boxes.tsv."""
    out = {}
    for n, row in enumerate(BOXES.read_text(encoding="utf-8").splitlines(), 1):
        if not row or row.startswith("#"):
            continue
        name, _, px, shot, note = row.split("\t")
        font, lines = re.search(r"\bFont(10|12)\b", note), re.search(r"\b(\d+) lines?\b", note)
        if not px.isdigit() or not font or not lines:
            raise ValueError(f"docs/boxes.tsv:{n}: wants a width in pixels, and Font10 or Font12 and the number of lines in the note")
        out[name] = (int(px), int(lines[1]), int(font[1]), shot)
    return out


def advances():
    """{font size: 256 widths} of the built fonts."""
    fs = unpack.files(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))
    return {s: nftr.advances(nftr.english(fs[f"font/Font{s}.NFTR"], s)) for s in (12, 10)}


def width(line, size, advance, name=NAME):
    """Pixels of one line in the font of `size`, codes left out and values at their widest (`name`: that of a %s)."""
    px = HERO * line.count("@un>") + TEAM * line.count("@tn>")
    line = CODE.sub("", line)
    for conv in VALUE.findall(line):
        px += name if conv[-1] == "s" else NUMBER if conv[-1] in "dux" else 0
    line = VALUE.sub("", line).replace("%%", "%")
    return px + sum(advance[size][ord(c)] if c.isascii() else size for c in line)


def problems(rows, advance, field="en", box=None):
    """[(id, message)] of the entries whose text in `field` does not fit its box."""
    box, out = box or boxes(), []
    for r in rows:
        if not r[field] or r["box"] not in box or r["box"] == "banner":
            continue
        px, count, size, _ = box[r["box"]]
        px = WIDER.get(r["id"], px)
        lines = r[field].split(script.NL)
        if len(lines) > count:
            out.append((r["id"], f"{len(lines)} lines, {r['box']} has {count}"))
        value = box[VALUE_FROM[r["box"]]][0] if r["box"] in VALUE_FROM else NAME
        for line in lines:
            if (w := width(line, size, advance, value)) > px:
                out.append((r["id"], f"{w} px, {r['box']} has {px}: {line}"))
    return out


def export(rows):
    """work/text.tsv for the skill's boxes.py."""
    def flat(text):
        return CODE.sub("", text.replace("@un>", "Nathaniel"[:8]).replace("@tn>", "Team Name ")).replace(script.NL, "\\n").replace("\t", " ")
    TEXT.parent.mkdir(exist_ok=True)
    TEXT.write_text("".join(f"{r['id']}\t{r['box']}\t{flat(r['jp'])}\t{flat(r['en'])}\n" for r in rows), encoding="utf-8")


def main():
    # The banner's title is drawn by the console's own menu, not by the game: no shot, and build.py checks its size.
    rows = [r for v in script.load().values() for r in v if r["box"] != "banner"]
    export(rows)
    gate = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/boxes.py"), str(TEXT), str(BOXES),
                           "--root", str(ROOT)])
    advance, box = advances(), boxes()
    bad = [f"{i}: {m}" for i, m in problems(rows, advance, "en", box)]
    over = [(i, m) for i, m in problems(rows, advance, "jp", box) if i not in JP_OVER]
    bad += [f"{i}: the Japanese has {m}" for i, m in over]
    left = sorted(set(box) - {r["box"] for r in rows})
    bad += [f"docs/boxes.tsv: no string uses {b}" for b in left]
    print("\n".join(bad[:60] + ([f"... {len(bad) - 60} more"] if len(bad) > 60 else [])))
    print(f"{len(rows)} strings in {len(box)} boxes, {len(bad)} problems")
    return int(bool(bad) or gate.returncode != 0)


if __name__ == "__main__":
    sys.exit(main())
