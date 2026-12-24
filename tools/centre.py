"""centre.py: is every centred text in the middle of its box? Measured with the skill's inkbox.py on the shots that are there.

    python -X utf8 tools/centre.py        after view.py all, swap.py and tour.py; exit 1 names what is off by more than 2 px

- answers: every button of every choice in work/qa/dlg. The buttons are found by their colour, so two, three or four are fine;
- the messages of tools/debug/swap.py: dialogs, shopkeepers, goals of a battle, save messages, episode titles, notices, line by line;
- the stage and map names on the page of a suspended battle (tour.py's resume jobs)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import script  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from inkbox import margins  # noqa: E402
from sheet import read_png  # noqa: E402

QA = ROOT / "work/qa"
CREAM, BLACK, WHITE = (247, 231, 148), (0, 0, 0), (255, 255, 255)
TOL = 2
BAR = (36, 184)  # left edge and width of an answer's button, inside its border
# swap.py's sets: (rect, colour of the text): each rect has its middle where docs/boxes.tsv says
SWAP = {
    "dialog": [((4, 260, 248, 44), BLACK)],
    "town": [((4, y, 248, 14), BLACK) for y in (154, 168)],
    "goals": [((44, 246, 200, 22), BLACK), ((12, 298, 200, 22), BLACK)],
    "data": [((4, 296, 248, 30), BLACK)],
    "chapters": [((14, 249, 228, 15), BLACK)],
    "notice": [((0, y, 256, 1), WHITE) for y in range(0)],
}
PAGE = [((8, 62, 240, 16), BLACK), ((98, 90, 148, 16), BLACK)]


def near(a, b, diff=24):
    return max(abs(x - y) for x, y in zip(a, b)) <= diff


def bars(rows, bpp):
    """The answer buttons of a shot: rects of the bottom screen that are cream at both ends."""
    out, start = [], None
    for y in range(192, 321):
        row = rows[y] if y < 320 else b""
        on = bool(row) and all(near(row[x * bpp:x * bpp + 3], CREAM) for x in (BAR[0] + 1, BAR[0] + BAR[1] - 2))
        if on and start is None:
            start = y
        if not on and start is not None:
            if y - start >= 8:
                out.append((BAR[0], start, BAR[1], y - start))
            start = None
    return out


def lines(rows, bpp):
    """Rects of the lines of white text on the black top screen, one per run of rows with ink."""
    ink = [any(b > 200 for b in rows[y][:256 * bpp]) for y in range(192)] + [False]
    out, start = [], None
    for y, on in enumerate(ink):
        if on and start is None:
            start = y
        if not on and start is not None:
            out.append(((0, start, 256, y - start), WHITE))
            start = None
    # a letter's dot or an underlength can stand apart from its line
    return [r for r in out if r[0][3] >= 6]


def measure(shot, rects, blank=0, **how):
    """[what is off] of the rects of one shot; blank: empty columns that belong to the last letter."""
    _, _, bpp, rows = shot
    bad = []
    for rect, ink in rects:
        m = margins(rows, bpp, rect, **(how or {"ink": ink, "diff": 90}))
        if m is None:
            bad.append(f"{rect}: no text")
        elif min(abs(m[0] - m[1]), abs(m[0] - m[1] + blank)) > TOL:
            bad.append(f"{rect}: {m[0]} px left, {m[1]} px right")
    return bad


def load(path):
    w, h, bpp, rows = read_png(str(path))
    return w, h, bpp, rows


def main():
    rows = [r for rs in script.load().values() for r in rs if r["en"]]
    choices = {r["id"]: r["en"].count(script.NL) + 1 for r in rows if r["box"] == "choice"}
    ends = {r["id"]: r["en"] for r in rows}
    bad, seen = [], {}
    shots = {p.stem: p for p in (QA / "dlg").glob("*/*.png") if p.parent.name != "sheets"}
    for i, n in choices.items():
        if i not in shots:
            bad.append(f"{i}: no shot")
            continue
        shot = load(shots[i])
        found = bars(shot[3], shot[2])
        why = [f"{len(found)} buttons, {n} answers"] if len(found) != n else \
            measure(shot, [(r, None) for r in found], bg=CREAM, diff=110)
        bad += [f"{i}: {w}" for w in why]
        seen["answers"] = seen.get("answers", 0) + n
    for name, rects in SWAP.items():
        files = sorted((QA / "swap" / name).glob("*.png"))
        if not files:
            bad.append(f"{name}: no shots, run tools/debug/swap.py")
        for p in files:
            shot = load(p)
            here = rects or lines(shot[3], shot[2])
            if name == "town":  # some messages have one line
                here = [r for r in here if margins(shot[3], shot[2], r[0], ink=BLACK, diff=90)] or here[:1]
            # the game centres by the letters' widths, and "?" ends in two empty columns
            blank = 2 if ends.get(p.stem, "").endswith("?") else 0
            bad += [f"{name} {p.stem}: {w}" for w in measure(shot, here, blank)]
            seen[name] = seen.get(name, 0) + 1
    files = sorted((QA / "tour/run/en").glob("resume_*/f[0-9]*.png"))
    if not files:
        bad.append("resume: no shots, run tools/tour.py 'resume_*'")
    for p in files:
        bad += [f"{p.parent.name}: {w}" for w in measure(load(p), PAGE)]
        seen["resume"] = seen.get("resume", 0) + 1
    print("\n".join(bad))
    print(f"centred texts measured: {', '.join(f'{k} {v}' for k, v in seen.items())}; {len(bad)} off")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
