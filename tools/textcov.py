"""textcov.py: name the script lines behind the text a play session logged.

    python -X utf8 tools/textcov.py            writes build/strings.tsv (id<TAB>key), the list human QA reads
    humanqa.py ... --strings build/strings.tsv --hook tools/debug/drawlog.lua --hook tools/debug/msglog.lua
                   --text-convert tools/textcov.py:convert

The hooks log text, not ids: DRAW and PLATE lines (drawlog.lua), MSG and ASK lines (msglog.lua). convert() looks each text up in
script/ and writes "TEXT <key>" lines. A text several lines share gives at most MOST of them, those of the running scenario
first. A key is the line's place in script/, so it holds while no line is added or removed."""
import collections
import functools
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import script  # noqa: E402

MOST = 3
VALUE = re.compile(r"%%|%-?\d*l?[sdux]")
CODE = re.compile(r"@[a-z]+\d*>")
LOGGED = re.compile(r"^(?:(DRAW|PLATE) .*?|(MSG|ASK) (\d+) )([0-9a-f/]+)\s*$")


def clean(text):
    return CODE.sub("", text).strip()


def pattern(line):
    """A regex for a format string as it is drawn, or None when it has too few letters of its own to tell it by."""
    out, at, own = "", 0, 0
    for m in VALUE.finditer(line):
        own += len(line[at:m.start()].strip())
        out += re.escape(line[at:m.start()]) + ("%" if m[0] == "%%" else ".*")
        at = m.end()
    own += len(line[at:].strip())
    return re.compile(out + re.escape(line[at:]) + r"\s*", re.S) if own >= 3 else None


@functools.cache
def index():
    """(ids in order, {box kind: {text: [key]}}, [(regex, key)])"""
    ids, exact, valued = [], collections.defaultdict(lambda: collections.defaultdict(list)), []
    for rows in script.load().values():
        for r in rows:
            ids.append(r["id"])
            key = len(ids)
            if not r["en"]:
                continue
            parts = [clean(x) for x in r["en"].split(script.NL)]
            kind = {"message": "MSG", "choice": "ASK"}.get(r["box"], "DRAW")
            exact[kind]["\n".join(parts).strip()].append(key)
            if kind == "MSG":
                continue
            for p in parts:
                if p and key not in exact[kind + " part"][p]:
                    exact[kind + " part"][p].append(key)
                if kind == "DRAW" and VALUE.search(p) and (rx := pattern(p)):
                    valued.append((rx, key))
    return ids, exact, valued


def lookup(line):
    """The keys of the script lines one logged line may be."""
    m = LOGGED.match(line)
    if not m:
        return []
    ids, exact, valued = index()
    kind = "DRAW" if m[1] else m[2]
    lines = [clean(bytes.fromhex(x).decode("cp932", "replace")) for x in m[4].split("/")]
    text = "\n".join(lines).strip()
    if not text:
        return []
    found = exact[kind].get(text, [])
    if not found and kind != "MSG":
        found = [k for x in text.split("\n") for k in exact[kind + " part"].get(x.strip(), [])[:MOST]]
    if not found and kind == "DRAW":
        found = [k for rx, k in valued if any(rx.fullmatch(x) for x in text.split("\n"))]
    if m[3]:
        here = f"{int(m[3]):03d}_"
        found = sorted(found, key=lambda k: not ids[k - 1].startswith(here))
    return list(dict.fromkeys(found))[:MOST]


def convert(in_dir, out_dir):
    """Every log.txt under in_dir becomes one of the same place under out_dir with TEXT lines."""
    for log in Path(in_dir).rglob("log.txt"):
        keys = {}
        for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
            keys.update(dict.fromkeys(lookup(line)))
        out = Path(out_dir) / log.relative_to(in_dir)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(f"TEXT {k:X}\n" for k in keys), encoding="utf-8")


def main():
    ids = index()[0]
    out = ROOT / "build/strings.tsv"
    out.write_text("".join(f"{i}\t{n:X}\n" for n, i in enumerate(ids, 1)), encoding="utf-8")
    print(f"{out.relative_to(ROOT).as_posix()}: {len(ids)} lines")


if __name__ == "__main__":
    main()
