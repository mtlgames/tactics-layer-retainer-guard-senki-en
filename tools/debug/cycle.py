"""cycle.py SET.. [--only N] [--out DIR]: shows every entry of a table that no list pages through, on the screen that draws it.

    python -X utf8 tools/debug/cycle.py names skills
    python -X utf8 tools/debug/cycle.py skills --only 6      the first six, to try it out

names   the 378 enemies, the lines of namelist_enemy and namelist and the contests' 176 contestants, on the name plate of the party screen: the battle's plate is the same
        function, but redraws only for another unit
skills  the 190 skills, in the battle's skill list with the help open
effects the details page (X) of the 189 skills in the party's skill list, each in the place of "No Equipment"

One cold boot per 110 entries: cycle.lua writes the bytes of the built ROM (string pool tokens included) into the running game
and makes it draw the screen again. The run fails if two entries with other bytes give one picture, or two plates with the same
name differ: then the bytes went to the wrong place. Shots DIR/<set>_K/<id>.png, sheets DIR/sheets/<set>-N.png, "TEXT <id>" lines in DIR/<set>_K/log.txt."""
import argparse
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ndspy.rom
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]
import glyphs  # noqa: E402
import script  # noqa: E402
import swap  # noqa: E402
import tour  # noqa: E402
import unpack  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd  # noqa: E402

GEAR = "u+be", "u+166", "u+16e", "s+2be"  # a unit's four skill numbers: every copy the battle keeps
PLATE = (12, 8, 152, 28)  # the letters of the name plate
# in a skill record: effect and special effect (line 2n of msgPursuit1 and 2, line 2n+1 when the strength 4 bytes on is below 0), shape
EFFECTS, SHAPE = (0xA0, 0xA8), 0xB0
SKILL, SKILL_SIZE = 0x139AC, 0xD0  # the skill records in the progress object, from the name on; record 0 is "No Equipment"
PART = 110  # entries per emulator run; the runs go side by side


def names(fs):
    def everyone(raw):
        return f"n+0={raw.split(bytes(1))[0].ljust(16, bytes(1)).hex()}"
    for i in range(378):
        yield f"enemydata_{i:03d}", everyone(fs[f"data/enemy/enemydata{i:03d}.dat"][:12])
    for i, raw in enumerate(fs["data/namelist_enemy.dat"].split(b"\r\n")):
        if raw:
            yield f"namelist_enemy_{i:03d}", everyone(raw[:15])
    for i, raw in enumerate(fs["data/namelist.dat"].split(b"\r\n")):
        if raw:
            yield f"namelist_{i:03d}", everyone(raw[:15])
    for i in range(176):
        yield f"contestcharadata_{i:03d}", everyone(fs["data/contestcharadata.dat"][i * 0x20:][:12])


def skills(fs):
    for i in range(1, 190):
        four = [1 + (i - 1 + k) % 189 for k in range(4)]
        raw = b"".join(k.to_bytes(2, "little") for k in four).hex()
        yield f"skilldata_{i:03d}", ";".join(f"{at}={raw}" for at in GEAR)


def effects(fs):
    for i in range(1, 190):
        yield f"effect_{i:03d}", f"c+{SKILL + i * SKILL_SIZE:x}={SKILL:08x}{SKILL_SIZE:x}"
    have = {r["id"] for rs in script.load().values() for r in rs if r["en"] or r["jp"] == "-"}
    for down in (0, 1):  # every effect and shape there is a text for, also those no skill has
        for e in range(63):
            codes = [e if f"msgPursuit{k}_{2 * e + down:03d}" in have else None for k in (1, 2)]
            if codes != [None, None]:
                pokes = [f"g+{SKILL + at:x}={(c or 0):02x}000000{'0100' if c is None or not down else 'ffff'}"
                         for at, c in zip(EFFECTS, codes)]
                yield f"code_{e:02d}{'_down' if down else ''}", ";".join(
                    [f"c+{SKILL + SKILL_SIZE:x}={SKILL:08x}{SKILL_SIZE:x}", *pokes, f"g+{SKILL + SHAPE:x}={e % 8:02x}"])


def read_effects(fs, shots, log):
    """Which of the effect texts the shots of the skill details show, letter by letter, into a log for tools/cover.py. Returns the
    shots with a field that is none of them."""
    text = glyphs.Text(fs["font/Font10.NFTR"])
    fields = [((78, 2), "Effect: ", "msgPursuit1"), ((148, 16), "Shape: ", "msgRange"), ((8, 30), "Special effect: ", "msgPursuit2")]
    rows = [{**r, "en": r["en"] or r["jp"]} for rs in script.load().values() for r in rs if r["en"] or r["jp"] == "-"]
    seen, odd = set(), []
    for i, p in shots:
        with Image.open(p) as im:
            im = im.convert("RGB")
            for (x, y), label, box in fields:
                hits = set()
                for r in (r for r in rows if r["box"] == box):
                    line = (label + r["en"]).encode("cp932")
                    w = text.line(line)[1]
                    part, after = im.crop((x, y, x + w + 2, y + 15)), im.crop((x + w + 2, y + 3, min(x + w + 14, 256), y + 12))
                    if min(after.convert("L").get_flattened_data()) > 100 and swap.drawn(text, line, part):
                        hits.add(r["id"])
                seen |= hits
                if not hits:
                    odd.append(f"{i} {box}")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("".join(f"TEXT {i}\n" for i in sorted(seen)), encoding="utf-8")
    return odd


# set: rows, scene, first frame, frames per entry, keys that draw it again, crop of the shot, tiles per sheet, keys before
SETS = {
    "names": (names, "party_dress", 1100, 46, "6 r", (0, 0, 256, 40), 48),
    "skills": (skills, "fight_skill_help", 2800, 110, "6 b;30 -;6 a;40 -;6 y", (0, 0, 256, 384), 12),
    "effects": (effects, "party_skill", 1220, 120, "6 x;50 -;6 x", (0, 0, 256, 48), 24,
                "300 -;6 a;150 -;6 up;40 -;6 up;40 -;6 a;60 -;6 x;80 -"),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sets", nargs="+", choices=SETS)
    ap.add_argument("--only", type=int)
    ap.add_argument("--rom", default=str(ROOT / "build/tactics-layer_en.nds"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/cycle"))
    a = ap.parse_args()
    fs, out, bad = unpack.files(ndspy.rom.NintendoDSRom(Path(a.rom).read_bytes())), Path(a.out).resolve(), 0

    def boot(job):
        s, k, rows = job
        make, scene, first, gap, keys, crop, per, *before = SETS[s]
        d = out / f"{s}_{k}"
        d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("*.png"):
            f.unlink()
        (d / "rows.tsv").write_text("".join(f"{i}\t{p}\n" for i, p in rows), encoding="utf-8")
        frames = first + gap * len(rows) + 10
        return run_cmd([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), a.rom, "--out", str(d), "--frames",
                        str(frames), "--script", str(ROOT / "tools/debug/warp.lua"), "--var", f"SCENE=[[{scene}]]",
                        *(["--var", f"PRESS=[[{before[0]}]]"] if before else []), "--script",
                        str(ROOT / "tools/debug/cycle.lua"), "--var", f"CYCLE_FILE=[[{(d / 'rows.tsv').as_posix()}]]", "--var",
                        f"CYCLE_FROM={first}", "--var", f"CYCLE_GAP={gap}", "--var", f"CYCLE_KEYS=[[{keys}]]", "--timeout",
                        str(120 + frames // 15)], d / "emu.log", 2400 + frames // 15)
    every = {s: list(SETS[s][0](fs))[:a.only] for s in a.sets}
    jobs = [(s, k // PART, rows[k:k + PART]) for s, rows in every.items() for k in range(0, len(rows), PART)]
    with ThreadPoolExecutor(4) as ex:
        codes = dict(zip([(s, k) for s, k, _ in jobs], ex.map(boot, jobs)))
    for s, rows in every.items():
        crop, per = SETS[s][5:7]
        shots, wrong, looks, bytes_of = [], [], {}, {}
        for n, (i, pokes) in enumerate(rows):
            p = out / f"{s}_{n // PART}" / f"{i}.png"
            if not p.exists():
                continue
            shots.append((i, p))
            with Image.open(p) as im:
                now = im.convert("RGB").crop(PLATE if s == "names" else crop).tobytes()
            if s != "effects" and bytes_of.setdefault(now, pokes) != pokes or s == "names" and looks.setdefault(pokes, now) != now:
                wrong.append(i)
        if s == "effects":  # many skills have the same details
            wrong = read_effects(fs, shots, out / s / "log.txt")
        rc = max(c for (x, _), c in codes.items() if x == s)
        print(f"{s}: exit {rc}, {len(shots)}/{len(rows)} shot, {len(wrong)} do not show their own bytes {wrong[:8]}")
        bad += rc != 0 or len(shots) < len(rows) or bool(wrong)
        whole = crop == (0, 0, 256, 384)
        tour.sheet([(i, p, None) for i, p in shots], out / "sheets" / f"{s}.png", None if whole else ",".join(map(str, crop)), 2, per)
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
