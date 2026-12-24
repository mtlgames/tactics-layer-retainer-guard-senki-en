"""swap.py [SET..] [--only N] [--out DIR]: shows messages that only rare moments bring up, in the box of a screen that is easy to reach.

    python -X utf8 tools/debug/swap.py            all sets
    python -X utf8 tools/debug/swap.py dialog --only 4

The game reads its messages from data/msg/*.dat by line number. For each message a scratch copy of the built ROM gets that text in
the line a known screen asks for (the file keeps its size, its other lines are emptied); the screen is then reached as in
tools/tour.py and shot. The game draws it all itself: only the line number is other than in play. "%s" becomes Reinaria.
dialog also shows the few strings from code and other files that belong in the same band across the screen.
Shots DIR/<set>/<id>.png, sheets DIR/sheets/<set>-N.png, "TEXT <id>" lines in DIR/<set>/log.txt for tools/cover.py."""
import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import ndspy.rom
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]
import glyphs  # noqa: E402
import save  # noqa: E402
import script  # noqa: E402
import tour  # noqa: E402
import unpack  # noqa: E402
import view  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd  # noqa: E402

BAND = ("msgWireless", "skills_full", "prize", "msgNonEquip.learned", "room_title", "room_wait", "room_prompt", "battlefield")
STRESS = "--sav=work/saves/stress_full.dsv"
# set: file, lines the screen asks for, boxes whose text is shown there, scene, keys, frame of the shot, options, crop (x,y,w,h),
# font size
SETS = {
    "dialog": ("msgDialog", (4,), ("msgDialog", *BAND), "name_confirm", "", 2290, [], "0,252,256,60", 12),
    "town": ("msgWorldMap", (2, 3), ("msgWorldMap",), "cleaner", "", 1390, [], "0,140,256,56", 10),
    "goals": ("msgMission", (1, 2), ("msgMission",), "fight_goals", "", 2690, [], "0,192,256,160", 12),
    "data": ("msgData", (1,), ("msgData",), "title_load_empty", "", 1890, [], "0,252,256,100", 12),
    "chapters": ("chapter_title", (0, 1, 2, 3), ("chapter_title",), "-", ";".join(save.LOAD.split(";")[:7]), 1850, [STRESS],
                 "0,192,256,100", 12),
    # the stages whose battle opens with a talk, so that the menu keys of fight_resume fail there: on the page of stage 5
    "stages": ("stagename", (5,), ("stagename",), "resume_05", "", 4990, [], "0,0,256,192", 12),
    # strings of the code: put in RAM in the place of the first notice of a boot with a blank save (swap.lua), the ROM as built
    "notice": (None, (0,), ("notice", "wifi", "wifi_code"), "-", "", 270, [], "0,48,256,112", 12),
}
NOTICE = b"Initializing the save data"


def drawn(text, line, picture):
    """Is the line in the picture, exactly, letter by letter, once at least? Its ink dark (or white on black), all between it not."""
    want = text.line(line)[0]
    want = want[want.any(axis=1)][:, :max(np.flatnonzero(want.any(axis=0))) + 1]
    grey = np.asarray(picture.convert("L")).astype(int)
    h, w = want.shape
    return any((ink[y:y + h, x:x + w] == want).all() for ink in (grey < 70, grey > 230) for y in range(ink.shape[0] - h + 1)
               for x in range(ink.shape[1] - w + 1) if ink[y, x] == want[0, 0])


def variant(rom, at, end, hosts, texts, path):
    """A copy of the ROM whose file at..end has `texts` in its lines `hosts` and nothing in the others."""
    lines = [b""] * (max(hosts) + 1)
    for h, t in zip(hosts, texts):
        lines[h] = t
    raw = b"\r\n".join(lines) + b"\r\n"
    if len(raw) > end - at:
        raise ValueError(f"{texts} does not fit the file")
    raw += b"\r\n" * ((end - at - len(raw)) // 2) + b"\n" * ((end - at - len(raw)) % 2)
    path.write_bytes(rom[:at] + raw + rom[end:])


def rows_of(name):
    """[(ids, texts for the host lines)]"""
    file, hosts, boxes, *_ = SETS[name]
    rows = [r for rs in script.load().values() for r in rs if r["en"] and r["box"] in boxes]
    if name == "stages":
        rows = [r for r in rows if int(r["id"][-3:]) in tour.TALKS]
    out = []
    for r in rows:
        t = r["en"].replace("%s", "Reinaria").replace("%d", "10").replace("%06d", "052100").replace(script.NL, "\n").encode("cp932")
        out.append(([r["id"]], [t] * len(hosts) if name != "town" else [t, b""]))
    if name == "town":  # a message of two lines, the second in the next row of the file
        two = {r["id"]: t for (r, t) in zip(rows, [o[1][0] for o in out])}
        out = [([i, *([j] if (j := f"{i[:-3]}{int(i[-3:]) + 1:03d}") in two else [])], [two[i], two.get(j, b"")]) for i in two
               if f"{i[:-3]}{int(i[-3:]) - 1:03d}" not in two]
    return out


def notice_place(rom):
    """(address of the notice's entry in the table of the string pool, address of the pool's first string): the strings there are
    names for lists, which nothing needs while the game boots."""
    table, first, strings = view.pool(rom)
    return table + 4 * next(i for i, s in enumerate(strings) if s.startswith(NOTICE)), first


def as_stored(fs):
    """{text: the bytes its line has in the built file}: a long line is a token of the string pool there."""
    out = {}
    for r in (r for rs in script.load().values() for r in rs if r["en"]):
        stem, _, n = r["id"].rpartition("_")
        if d := fs.get(f"data/msg/{stem}.dat"):
            out[r["en"].replace(script.NL, "\n").encode("cp932")] = d.split(b"\r\n")[int(n)]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sets", nargs="*", choices=[*SETS, []])
    ap.add_argument("--only", type=int)
    ap.add_argument("--rom", default=str(ROOT / "build/tactics-layer_en.nds"))
    ap.add_argument("--out", default=str(ROOT / "work/qa/swap"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    raw, out = Path(a.rom).read_bytes(), Path(a.out).resolve()
    rom = ndspy.rom.NintendoDSRom(raw)
    fat = int.from_bytes(raw[0x48:0x4C], "little")
    jobs = scenes()
    ptr, room = notice_place(rom)
    todo = [(s, ids, texts) for s in a.sets or SETS for ids, texts in rows_of(s)[:a.only]]
    stored = as_stored(unpack.files(rom))

    def run(item):
        s, ids, texts = item
        file, hosts, _, scene, keys, at, extra, *_ = SETS[s]  # notice: no file
        d = out / s / ids[0]
        d.mkdir(parents=True, exist_ok=True)
        shot = out / s / f"{ids[0]}.png"
        shot.unlink(missing_ok=True)
        if not file:
            cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), a.rom, "--out", str(d), "--frames", str(at + 5),
                   "--shots", str(at), "--script", str(ROOT / "tools/debug/swap.lua"), "--var", f"PTR={ptr}", "--var", f"AT={room}", "--var",
                   f"TEXT=[[{texts[0].hex()}]]", "--timeout", "300"]
            rc = run_cmd(cmd, d / "emu.log", 2400)
            if (f := d / f"f{at:06d}.png").exists():
                os.replace(f, shot)
            return rc
        n = rom.filenames.idOf(f"data/msg/{file}.dat")
        lo, hi = (int.from_bytes(raw[fat + n * 8 + k:fat + n * 8 + k + 4], "little") for k in (0, 4))
        copy = d / "swap.nds"
        variant(raw, lo, hi, hosts, [stored.get(t, t) for t in texts], copy)
        try:
            j = {**jobs.get(scene, {"scene": scene, "keys": "", "extra": []}), "frames": at + 5, "shots": f"{at}-{at}/1"}
            j |= {"extra": j["extra"] + extra, "keys": keys or j["keys"]}
            if tour.scripted(j):
                cmd, up = tour.command(j, copy, d, False), 0
            else:
                got = tour.states({ids[0]: j}, copy, d / "state")
                if ids[0] not in got:
                    return 3
                cmd, up = tour.on(j, *got[ids[0]], copy, d, d / "state" / f"{ids[0]}.dst"), got[ids[0]][0]
            rc = run_cmd([*cmd, "--timeout", "300"], d / "emu.log", 2400)
            if (f := d / f"f{at - up:06d}.png").exists():
                os.replace(f, shot)
            return rc
        finally:
            copy.unlink(missing_ok=True)
            for f in (d / "state").glob("*.dst"):
                f.unlink()

    with ThreadPoolExecutor(a.workers) as ex:
        codes = list(ex.map(run, todo))
    bad = 0
    for s in dict.fromkeys(t[0] for t in todo):
        box = tuple(map(int, SETS[s][7].split(",")))
        text = glyphs.Text(unpack.files(rom)[f"font/Font{SETS[s][8]}.NFTR"])
        shots, wrong, log = [], [], []
        mine = [(ids, texts, rc) for (x, ids, texts), rc in zip(todo, codes) if x == s]
        for ids, texts, rc in mine:
            p = out / s / f"{ids[0]}.png"
            if rc or not p.exists():
                wrong.append(ids[0])
                continue
            with Image.open(p) as im:
                part = im.convert("RGB").crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
            if not all(drawn(text, x, part) for t in texts for x in t.split(b"\n") if x.strip()):
                wrong.append(ids[0])
                continue
            shots.append(("+".join(ids) + ": " + " / ".join(t.decode("cp932") for t in dict.fromkeys(texts))[:60], p, None))
            log += ids
        (out / s / "log.txt").write_text("".join(f"TEXT {i}\n" for i in log), encoding="utf-8")
        tour.sheet(shots, out / "sheets" / f"{s}.png", SETS[s][7], 2, 24)
        print(f"{s}: {len(shots)}/{len(mine)} show their text, letter by letter. {'Not: ' + ' '.join(wrong) if wrong else ''}")
        bad += len(wrong)
    return int(bad > 0)


def scenes():
    """tour.py's jobs, with the keys of the scenes themselves left to warp.lua."""
    return tour.jobs()


if __name__ == "__main__":
    sys.exit(main())
