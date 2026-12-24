"""drawlog.py [JOBS.txt] [--out DIR] [--rom ROM] [--read]: where the marker build draws each kind of string.

    python -X utf8 tools/debug/drawlog.py                  every menu scene of scenes.tsv (about 75, two minutes)
    python -X utf8 tools/debug/drawlog.py jobs.txt         scenes of your own, in explore.py's job format
    python -X utf8 tools/debug/drawlog.py --read           no run: read the logs already in DIR again

Needs build/marker.nds and its tag list (marker.py). Runs the scenes with drawlog.lua in explore.py, then writes
DIR/places.tsv, one row per box, screen position and alignment: box, x, y, align, font, times, scenes, one example. Prints
the boxes nothing has drawn yet. Logs of earlier runs in DIR count too, so scenes can be added in several runs.
x is the left edge, the middle or the right edge of the line, as `align` says; a name plate has its caller's address there.
The runs use the slow core (hooks need it), about ten seconds per 1000 frames: ask for the scenes you need."""
import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAGS = ROOT / "work/qa/marker/tags.tsv"
SCENES = ROOT / "tools/debug/scenes.tsv"
MOVING = ("prologue", "staffrolldata.lines")  # redrawn at every step
ORIGIN = {0x08: "left", 0x10: "middle", 0x20: "right"}


def menu_jobs():
    """A job line for every named scene: the numbered stories, battles and contests show nothing else."""
    for row in SCENES.read_text(encoding="utf-8").splitlines():
        if row and not row.startswith("#") and not re.match(r"(story|battle|contest)_\d", row):
            scene, _, frames = row.split("\t")[:3]
            yield f"{scene} | {scene} | | {frames} |"


def run(jobs, rom, out):
    lines = [x.split("#")[0].rstrip() for x in jobs]
    lines = [x if x.count("|") == 4 else x + " |" * (4 - x.count("|")) for x in lines if x.strip()]
    listing = out / "jobs.txt"
    listing.write_text("".join(f"{x} --debugger --script=tools/debug/drawlog.lua\n" for x in lines), encoding="utf-8")
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/explore.py"), str(listing), "--rom", rom,
                    "--out", str(out)], cwd=ROOT, check=True)


def read(out):
    """{(box, x, y, align, font number): [scenes, times, example]} and the boxes seen, from the logs under `out`."""
    boxes = {t: b for t, _, b, _ in (r.split("\t") for r in TAGS.read_text(encoding="utf-8").splitlines())}
    places, tags = defaultdict(lambda: [set(), 0, ""]), defaultdict(set)
    for log in sorted(out.glob("*/log.txt")):
        for caller, name in re.findall(r"^PLATE (\w+) (\w+)", log.read_text(errors="replace"), re.M):
            text = bytes.fromhex(name).decode("cp932", "replace")
            tag = next((w for w in re.findall(r"[A-Z][a-z]*\d+", text) if w in boxes), None)
            tags[boxes.get(tag, "(no tag)")].add(tag)
            place = places[boxes.get(tag, "(no tag)"), caller, "plate", "left", "-"]
            place[0].add(log.parent.name)
            place[1] += 1
            place[2] = max(place[2], text, key=len)
        for m in re.finditer(r"^DRAW (-?\d+) (-?\d+) (\w+) (\w+) \w+ (\d+) (\d+) (\w+)", log.read_text(errors="replace"), re.M):
            text = bytes.fromhex(m[7]).decode("cp932", "replace")
            tag = next((w for w in re.findall(r"[A-Z][a-z]*\d+", text) if w in boxes), None)
            if not tag and re.match(r"\d+ T", text):
                continue  # a later line of an entry, its first line has the tag
            box = boxes.get(tag, "(no tag)")
            tags[box].add(tag)
            x, y = ("moves", "moves") if box in MOVING else (int(m[1]), int(m[2]))
            place = places[box, x, y, next((v for k, v in ORIGIN.items() if int(m[3], 16) & k), "?"), m[4]]
            place[0].add(log.parent.name)
            place[1] += 1
            place[2] = max(place[2], text.replace("\n", "[n]"), key=len)
    return places, tags, set(boxes.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", nargs="?")
    ap.add_argument("--rom", default=str(ROOT / "build/marker.nds"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/drawlog"))
    ap.add_argument("--read", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if not a.read:
        run(Path(a.jobs).read_text(encoding="utf-8").splitlines() if a.jobs else menu_jobs(), a.rom, out)
    places, tags, known = read(out)
    rows = ["\t".join(map(str, (*k, n, ",".join(sorted(s)[:6]), ex))) for k, (s, n, ex) in sorted(places.items(), key=str)]
    (out / "places.tsv").write_text("box\tx\ty\talign\tfont\ttimes\tscenes\texample\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} places -> {(out / 'places.tsv').as_posix()}")
    print("not drawn yet:", ", ".join(sorted(known - set(tags))))


if __name__ == "__main__":
    main()
