"""tour.py [LABEL..]: the phase 8 screen tour. Runs every scene on the English build and on the original, one sheet each.

    python -X utf8 tools/tour.py                    everything that is not up to date
    python -X utf8 tools/tour.py party 'story_*'    only these labels (globs)
    python -X utf8 tools/tour.py --list             the labels

The scenes: every row of tools/debug/scenes.tsv, and the jobs of tools/debug/tour.txt (explore.py's format; there a word
like shots=600-3000/200 or max=12 in the last field sets which frames are taken and how many are kept).
One boot warps to forty scenes and saves a state of each as it comes up; from there each scene runs without a script, which is
fifteen times faster. Scenes with a cheat or a hook keep their script, from a cold boot. `--log` runs them once more on the slow
core and logs every string the game draws (drawlog.lua, for tools/cover.py): about ten times slower, so start it detached.
Frames that hardly differ from the one before are left out; the original's frame stands under the English one:
work/qa/tour/sheets/<label>.png. Dialogue: tools/debug/view.py.
A scene whose run passed on the same ROM with the same job is skipped, so a stopped tour goes on where it was."""
import argparse
import fnmatch
import hashlib
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools/debug")]
import save  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import current, run_cmd, run_pool  # noqa: E402

BUILT = ROOT / "build/tactics-layer_en.nds"
OUT = ROOT / "work/qa/tour"
JOBS = ROOT / "tools/debug/tour.txt"
LUA = [ROOT / "tools/debug" / f for f in ("warp.lua", "drawlog.lua", "force.lua")]
W, H = 256, 384
CHUNK = 40  # scenes whose states one boot makes
TALKS = (4, 16, 24, 36, 37)  # stages whose battle opens with a talk, where nobody can suspend yet: swap.py shows their names


def words(text):
    """The last field: words with a space inside [[..]] stay whole."""
    return re.findall(r"(?:\[\[.*?\]\]|\S)+", text)


def jobs():
    """{label: dict(scene, keys, frames, extra, shots, max)}"""
    out = {}
    for row in (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines():
        if row and row[0] != "#":
            scene, _, frames = row.split("\t")[:3]
            out[scene] = dict(scene=scene, keys="", frames=int(frames), extra=[], shots=None, max=8)
    for row in JOBS.read_text(encoding="utf-8").splitlines() if JOBS.exists() else []:
        row = row.split("#")[0].strip()
        if not row:
            continue
        label, scene, keys, frames, extra = ([x.strip() for x in row.split("|")] + [""] * 4)[:5]
        if label in out:
            sys.exit(f"{JOBS.name}: {label} is there twice, or in scenes.tsv")
        keys = keys.replace("LOAD", save.LOAD)
        keys = re.sub(r"(\d+)\*\((.*?)\)", lambda m: ";".join([m[2]] * int(m[1])), keys)
        j = dict(scene=scene, keys=keys, frames=int(frames), extra=[], shots=None, max=8)
        for w in words(extra):
            k, _, v = w.partition("=")
            if k in ("shots", "max", "crop", "per"):
                j[k] = int(v) if k in ("max", "per") else v
            else:
                j["extra"].append(w)
        out[label] = j
    for n in sorted({s[6:9] for s in out if s.startswith("story_")}):  # each story scenario played on from its start
        out[f"play_{n}"] = dict(scene=f"story_{n}", keys="", frames=6000, extra=["--mash=24"], shots="700-5980/240", max=12)
    for n in sorted(set(range(73)) - set(TALKS)):  # the page of a suspended battle: its stage number is changed before the save
        out[f"resume_{n:02d}"] = dict(scene="fight_resume", keys="", frames=5000, extra=[f"LATE=[[51c={n:02x}]]"],
                                      shots="4990-4990/1", max=1, crop="0,0,256,192", into="resume")
    return out


def frames(j):
    """The frames to shoot: shots=FROM-TO/STEP, else eight spread over the scene, the last frame always."""
    if j["shots"]:
        lo, hi, step = map(int, re.fullmatch(r"(\d+)-(\d+)/(\d+)", j["shots"]).groups())
        return sorted({*range(lo, hi + 1, step), hi})
    start = 550
    step = max(50, (j["frames"] - 10 - start) // 7)
    return sorted({*range(start, j["frames"] - 10, step), j["frames"] - 10})


def scripted(j):
    """Does the scene need its script to the end: a cheat, a hook, an emulator option? The others go on from a state."""
    text = LUA[0].read_text(encoding="utf-8")
    cheats = set(re.findall(r"^  (\w+) = \{.*\b(?:win|lose|weak|mash) = ", text, re.M))
    simple = all(re.match(r"(SETVARS|POKE|LATE|ALL)=|--mash=", w) for w in j["extra"])
    return j["scene"] == "-" or j["scene"] in cheats or not simple


def states(todo, rom, d):
    """Makes DIR/<label>.dst for every scene in one boot; returns {label: (frame it is up, its own keys)}."""
    d.mkdir(parents=True, exist_ok=True)
    items = []
    for n, j in todo.items():
        opts = [w.replace("[[", "").replace("]]", "").replace(",", "|").replace("=", ":", 1) for w in j["extra"] if w[0] != "-"]
        items.append(f"{n}={j['scene']}" + ("+" + ",".join(opts) if opts else ""))
    log = d / "log.txt"
    log.unlink(missing_ok=True)
    run_cmd([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(rom), "--out", str(d), "--frames",
             str(1000 + 400 * len(items)), "--script", str(LUA[0]), "--var", f"STATES=[[{' '.join(items)}]]", "--var",
             f"STATES_DIR=[[{d.as_posix()}/]]", "--timeout", str(100 + 20 * len(items))], d / "emu.log", 2400 + 20 * len(items))
    text = log.read_text(errors="replace") if log.exists() else ""
    return {m[1]: (int(m[2]), m[3].strip()) for m in re.finditer(r"^STATE (\S+) (\d+) ?(.*)$", text, re.M)}


def on(j, up, keys, rom, out, state):
    """The rest of a scene from its state. Frame numbers go on counting from the cold boot, `up` frames before."""
    return [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(rom), "--out", str(out), "--state-in", str(state),
            "--frames", str(j["frames"] - up), "--shots", ",".join(str(f - up) for f in frames(j) if f > up),
            "--route-str", j["keys"] or keys or "1 -", *(x for w in j["extra"] if w[0] == "-" for x in w.split("=", 1))]


def command(j, rom, out, log):
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), str(rom), "--out", str(out),
           "--frames", str(j["frames"]), "--shots", ",".join(map(str, frames(j)))]
    if j["scene"] != "-":  # "-": no warp, the keys are a route from power-on (saves)
        cmd += ["--script", str(LUA[0]), "--var", f"SCENE=[[{j['scene']}]]"]
        if j["keys"]:
            cmd += ["--var", f"PRESS=[[{j['keys']}]]"]
    elif j["keys"]:
        cmd += ["--route-str", j["keys"]]
    for w in j["extra"]:
        cmd += w.split("=", 1) if w.startswith("--") else ["--var", w]
    if log and "--debugger" not in j["extra"]:
        cmd += ["--debugger"]
    if log:
        cmd += ["--script", str(LUA[1])]
    return cmd


def pick(shots, most):
    """The shots that differ from the last one kept in more than 3 % of the pixels; the last shot always."""
    kept = []
    for p in shots:
        im = Image.open(p).convert("RGB")
        if kept:
            d = ImageChops.difference(im, kept[-1][1]).convert("L").point(lambda v: 255 if v > 8 else 0)
            if d.histogram()[255] < 0.03 * W * H:
                if p == shots[-1]:
                    kept[-1] = (p, im)
                continue
        kept.append((p, im))
    while len(kept) > most:  # thin out evenly, never the last
        del kept[len(kept) // 2 - 1 if len(kept) % 2 else 0]
    return [p for p, _ in kept]


def sheet(shots, path, crop=None, zoom=2, per=12):
    """shots: [(caption, English file, original's file or None)], `per` a sheet, then <name>-2.png and so on. The original's frame
    goes under the English one: about 1,550 pixels both ways, which a reviewer sees unshrunk. Side by side at the frames' own
    size, the reviewer could not read the small text."""
    box = tuple(map(int, crop.split(","))) if crop else (0, 0, W, H)
    w, h = box[2] * zoom, box[3] * zoom
    path.parent.mkdir(parents=True, exist_ok=True)
    for old in path.parent.glob(f"{path.stem}-[0-9]*.png"):  # there may be fewer pages now
        old.unlink()
    for at in range(0, len(shots), per):
        part = shots[at:at + per]
        cols = min(1560 // (w + 4), len(part))
        step = (h + 14) * max(sum(x is not None for x in s[1:]) for s in part)
        im = Image.new("RGB", ((w + 4) * cols, step * ((len(part) + cols - 1) // cols)), "#402")
        draw = ImageDraw.Draw(im)
        for k, (caption, *files) in enumerate(part):
            for j, p in enumerate(files):
                x, y = k % cols * (w + 4), k // cols * step + j * (h + 14)
                if p and p.exists():
                    draw.text((x + 2, y + 1), caption + " original" * j, fill="white")
                    tile = Image.open(p).convert("RGB").crop((box[0], box[1], box[0] + box[2], box[1] + box[3]))
                    im.paste(tile.resize((w, h), Image.NEAREST), (x, y + 13))
        im.save(path if not at else path.with_name(f"{path.stem}-{at // per + 1}.png"))


def sheets(todo):
    """The contact sheets: lists as crops, story scenes whole at their own size, everything else whole at twice the size."""
    joined = {}
    for n, j in todo.items():
        shots = [p for p in (OUT / "run/en" / n / f"f{f:06d}.png" for f in frames(j)) if p.exists()]
        if not shots:
            continue
        if j.get("into"):
            joined.setdefault(j["into"], []).extend((n, p, None) for p in shots)
        elif j.get("crop"):
            sheet([(p.stem, p, None) for p in shots], OUT / "sheets" / f"{n}.png", j["crop"], 2, j.get("per", 12))
        else:
            small = j["scene"].startswith("story_")
            sheet([(p.stem, p, OUT / "run/jp" / n / p.name) for p in pick(shots, j["max"])], OUT / "sheets" / f"{n}.png", None,
                  1 if small else 2, 12 if small else 3)
    for n, shots in joined.items():
        sheet(shots, OUT / "sheets" / f"{n}.png", todo[shots[0][0]]["crop"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("labels", nargs="*")
    ap.add_argument("--rom", default=str(BUILT))
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--log", action="store_true", help="English only, slow core: log the strings drawn, for tools/cover.py")
    a = ap.parse_args()
    todo = {n: j for n, j in jobs().items() if not a.labels or any(fnmatch.fnmatch(n, p) for p in a.labels)}
    if a.list or not todo:
        print("\n".join(todo) or "no such label")
        return int(not todo)
    roms = {"log": Path(a.rom)} if a.log else {"en": Path(a.rom), "jp": next((ROOT / "rom").glob("*.nds"))}
    base = {k: hashlib.sha1(p.read_bytes() + b"".join(f.read_bytes() for f in LUA)).hexdigest() for k, p in roms.items()}

    def run(item):
        kind, name = item.split("/", 1)
        d = OUT / "run" / kind / name
        d.mkdir(parents=True, exist_ok=True)
        for f in [*d.glob("*.png"), d / "log.txt"]:
            f.unlink(missing_ok=True)
        j = todo[name]
        limit = 120 + j["frames"] // (10 if a.log or "--debugger" in j["extra"] else 25)
        state = OUT / "states" / kind / f"{name}.dst"
        if a.log or scripted(j):
            cmd = command(j, roms[kind], d, a.log)
        elif item in up and state.exists():
            cmd = on(j, *up[item], roms[kind], d, state)
        else:
            return 3
        rc = run_cmd([*cmd, "--timeout", str(limit)], d / "emu.log", limit + 1800)  # emu.py may queue for a slot first
        if item in up:
            for f in sorted(d.glob("f[0-9]*.png"), reverse=True):
                f.rename(d / f"f{int(f.stem[1:]) + up[item][0]:06d}.png")
            if rc == 0:
                state.unlink()
        return rc

    def key(item):
        kind, name = item.split("/", 1)
        return hashlib.sha1((base[kind] + repr(todo[name])).encode()).hexdigest()

    def marker(item):
        return OUT / "run" / item / "done"

    items, up = [f"{k}/{n}" for n, j in todo.items() for k in roms if k != "jp" or not j.get("crop")], {}
    fresh = [i for i in items if not current(marker(i), key(i)) and not a.log and not scripted(todo[i.split("/", 1)[1]])]
    parts = [part[k:k + CHUNK] for r in roms for part in [[i for i in fresh if i.startswith(r + "/")]] for k in range(0, len(part), CHUNK)]
    with ThreadPoolExecutor(a.workers) as ex:
        def make(part):
            kind = part[0].split("/")[0]
            got = states({i.split("/", 1)[1]: todo[i.split("/", 1)[1]] for i in part}, roms[kind], OUT / "states" / kind / part[0][3:])
            for n in got:
                (OUT / "states" / kind / part[0][3:] / f"{n}.dst").replace(OUT / "states" / kind / f"{n}.dst")
            return {f"{kind}/{n}": v for n, v in got.items()}
        for got in ex.map(make, parts):
            up.update(got)
    if lost := [i for i in fresh if i not in up]:
        print("NO STATE", " ".join(lost))
    res = run_pool(items, run, workers=a.workers, key=key, marker=marker, cost=lambda i: todo[i.split("/", 1)[1]]["frames"])
    if not a.log:
        sheets(todo)
    bad = {n: r for n, r in res.items() if r not in ("ok", "skipped")}
    print(f"{len(res) - len(bad)}/{len(res)} runs ok, {sum(r == 'skipped' for r in res.values())} of them skipped")
    for n, r in bad.items():
        print("FAIL", n, r)
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
