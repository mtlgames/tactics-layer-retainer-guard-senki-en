"""explore.py JOBS.txt [--shots N] [--every F] [--cols C] [--rom ROM] [--out DIR]: try many warps at once, one montage.

JOBS.txt, one run per line, "#" starts a comment:
    label | scene | keys | frames | NAME=lua NAME=lua .. --sav=FILE
keys and the rest may be empty; "--opt=value" words go to emu.py as they are. keys: "60 -;6 a;..." pressed once the scene is up. frames: run length (default 1200).
A scene written @path/to/state.dst starts from that savestate instead of a cold boot, and plays keys as its route.
The montage (DIR/montage.png) shows the last N shots of each run, F frames apart (default 1 shot, 200 frames).
Prints each run's exit code and last logged state. Scene names: tools/debug/warp.lua."""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

W, H = 192, 288


def jobs(path):
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            f = [x.strip() for x in line.split("|")] + [""] * 4
            yield f[0], f[1], f[2], int(f[3] or 1200), f[4].split()


def run(job, a):
    name, scene, keys, frames, extra = job
    d = Path(a.out) / name
    d.mkdir(parents=True, exist_ok=True)
    shots = [frames - i * a.every for i in reversed(range(a.shots))]
    for p in shots:
        (d / f"f{p:06d}.png").unlink(missing_ok=True)
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts" / "emu.py"), a.rom, "--out", str(d),
           "--script", str(ROOT / "tools/debug/warp.lua"), "--frames", str(frames), "--shots", ",".join(map(str, shots))]
    if scene.startswith("@"):
        cmd += ["--state-in", scene[1:]]
    else:
        cmd += ["--var", f"SCENE=[[{scene}]]"]
    if a.states:
        cmd += ["--state-out", str(d / "end.dst")]
    if keys and scene.startswith("@"):
        cmd += ["--route-str", keys]
    elif keys:
        cmd += ["--var", f"PRESS=[[{keys}]]"]
    for v in extra:
        cmd += v.split("=", 1) if v.startswith("--") else ["--var", v]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = d / "log.txt"
    state = [x for x in log.read_text(errors="replace").splitlines() if "scene=" in x] if log.exists() else []
    return r.returncode, (r.stdout + r.stderr)[-300:], state[-1] if state else "", [d / f"f{p:06d}.png" for p in shots]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs")
    ap.add_argument("--shots", type=int, default=1)
    ap.add_argument("--every", type=int, default=200)
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--states", action="store_true", help="keep each run's last frame as DIR/<label>/end.dst")
    ap.add_argument("--rom", default=str(next((ROOT / "rom").glob("*.nds"))))
    ap.add_argument("--out", default=str(ROOT / "work/debug/explore"))
    a = ap.parse_args()
    js = list(jobs(a.jobs))
    order = sorted(range(len(js)), key=lambda i: -js[i][3])  # longest first, so none is left running alone at the end
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 4) // 2)) as ex:  # other projects' emulators share the machine
        done = dict(zip(order, ex.map(lambda i: run(js[i], a), order)))
    res = [done[i] for i in range(len(js))]
    cols = max(1, a.cols // a.shots)
    rows = (len(js) + cols - 1) // cols
    im = Image.new("RGB", (W * a.shots * cols, (H + 12) * rows), "#402")
    dr = ImageDraw.Draw(im)
    bad = 0
    for i, (j, (rc, text, state, shots)) in enumerate(zip(js, res)):
        x, y = i % cols * W * a.shots, i // cols * (H + 12)
        dr.text((x + 2, y), j[0], fill="white")
        for k, p in enumerate(shots):
            if p.exists():
                im.paste(Image.open(p).convert("RGB").resize((W, H)), (x + k * W, y + 12))
        print(f"{j[0]}: rc={rc} {state}" + (f"\n   {text}" if rc else ""))
        bad += rc != 0
    im.save(Path(a.out) / "montage.png")
    return bad > 0


if __name__ == "__main__":
    sys.exit(main())
