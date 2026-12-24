"""marker.py [--only BOX,BOX] [--px BOX=N,..] [--out ROM]: a ROM whose every string shows its own tag, then filler text.

    python -X utf8 tools/debug/marker.py                     every string marked -> build/marker.nds
    python -X utf8 tools/debug/marker.py --only choice       only these boxes, the rest stays Japanese (to bisect a hang)
    python -X utf8 tools/debug/marker.py --px choice=200     fill the lines of a box to 200 pixels

What it is for: a string without a tag on screen was never extracted, a tag nobody ever sees is not drawn, and a full line
shows where its box ends. A tag is the box's code and the entry's number in it ("Wn12" = the 12th weapondata.name);
work/qa/marker/tags.tsv lists tag, id, box and text. Lines are filled to the box's width in docs/boxes.tsv, to the byte
limit where there is none. In one entry of eight the line may outgrow its field, so it goes through the string pool."""
import argparse
import re
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import nftr  # noqa: E402
import script  # noqa: E402
import textboxes  # noqa: E402
import unpack  # noqa: E402

FILLER = "The quick brown fox jumps over the lazy dog while Sphinx of quartz judges my vow and packs five dozen jugs "
LONG_EVERY = 8


def codes(boxes):
    """{box: a short code of letters nobody else has}."""
    out, used = {}, set()
    for b in boxes:
        stem, _, field = b.partition(".")
        stem = stem.removeprefix("msg") or stem
        for c in (stem[0].upper() + (field[:1] or stem[1:2]).lower(), stem[:2].capitalize() + field[:1], stem[:3].capitalize() + field[-1:],
                  stem[:4].capitalize() + field[-2:]):
            if c not in used and c.isalpha():
                break
        used.add(c)
        out[b] = c
    return out


def fill(start, px, limit, advance):
    """start + filler, at most px pixels and limit characters, ending at a word where it can."""
    text, w = start, sum(advance[ord(c)] for c in start)
    for c in FILLER * 4:
        w += advance[ord(c)]
        if w > px or len(text) + 1 > limit:
            break
        text += c
    return text.rstrip()


def markers(rom, only=None, px=None):
    """[(tag, id, box, text)]."""
    fs = unpack.files(rom)
    advance = {s: nftr.advances(nftr.english(fs[f"font/Font{s}.NFTR"], s)) for s in (12, 10)}
    boxes = textboxes.boxes()
    room = {b: v[0] for b, v in boxes.items()} | (px or {})
    entries = [r for rows in script.entries(rom).values() for r in rows]
    slots = {s.id: s for s in script.slots(fs)}
    code = codes(dict.fromkeys(r["box"] for r in entries))
    seen, out = {}, []
    for r in entries:
        box, s = r["box"], slots[r["id"]]
        n = seen[box] = seen.get(box, 0) + 1
        if only and box not in only or box == "banner":
            continue
        tag = f"{code[box]}{n}"
        adv = advance[boxes[box][2] if box in boxes else 12]
        lines = r["jp"].split("[n]")
        whole = len(s.spans) == 1 and len(lines) > 1  # all lines share one place
        limit = (s.limit - len(lines) + 1) // len(lines) if whole else s.limit
        if n % LONG_EVERY == 1 and s.fixed and box in room and "%" not in r["jp"]:
            limit = 120
        convs = re.findall(r"%[-+0-9.]*[a-zA-Z]", r["jp"])
        japanese = max(len(x.encode("cp932")) for x in lines) * 6
        want = room.get(box, 400 if s.fixed else japanese)
        if box == "message" and n % 4:  # 18,000 full messages do not fit the cartridge
            want = min(want, japanese)
        text = []
        for i, jp in enumerate(lines):
            if not jp:
                text.append("")
                continue
            keep = " ".join(re.findall(r"%[-+0-9.]*[a-zA-Z]", jp))
            start = (tag if i == 0 or box in ("choice", "message") else str(i + 1)) + " " + (keep + " " if keep else "")
            if limit < len(start):
                start = tag[:limit]
            text.append(fill(start, want, limit, adv))
        text = "[n]".join(text)
        if len(convs) != len(re.findall(r"%[-+0-9.]*[a-zA-Z]", text)):
            text = r["jp"]  # no room for its own values
        out.append((tag, r["id"], box, text))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", default="")
    ap.add_argument("--px", default="")
    ap.add_argument("--out", default=str(ROOT / "build" / "marker.nds"))
    a = ap.parse_args()
    orig = unpack.ROM.read_bytes()
    px = {k: int(v) for k, v in (x.split("=") for x in a.px.split(",") if x)}
    rows = markers(ndspy.rom.NintendoDSRom(orig), set(a.only.split(",")) if a.only else None, px)
    tags = ROOT / "work/qa/marker/tags.tsv"
    tags.parent.mkdir(parents=True, exist_ok=True)
    tags.write_text("".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
    Path(a.out).write_bytes(build.build(orig, {i: t for _, i, _, t in rows}))
    print(f"{len(rows)} strings marked -> {a.out}, tags in {tags.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
