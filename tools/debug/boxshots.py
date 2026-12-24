"""boxshots.py [BOX..] [--rom ROM]: takes the proof shots of docs/boxes.tsv again, all or those named, on the marker ROM.

    python -X utf8 tools/debug/marker.py && python -X utf8 tools/debug/boxshots.py

Runs tools/debug/boxes.txt through explore.py and copies each run's last frame to work/qa/shots/<label>.png. Exits 1 if a
run fails or a shot of docs/boxes.tsv has no run. Look at work/qa/boxes/montage.png: a warp that went astray still gives a
picture."""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import textboxes  # noqa: E402

JOBS = ROOT / "tools" / "debug" / "boxes.txt"
OUT = ROOT / "work" / "qa" / "boxes"
SHOTS = ROOT / "work" / "qa" / "shots"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("box", nargs="*")
    ap.add_argument("--rom", default=str(ROOT / "build" / "marker.nds"))
    a = ap.parse_args()
    jobs = {x.split("|")[0].strip(): x for x in JOBS.read_text(encoding="utf-8").splitlines() if x and x[0] != "#"}
    if unknown := set(a.box) - jobs.keys():
        sys.exit(f"no run for {sorted(unknown)} in {JOBS.name}")
    want = a.box or list(jobs)
    OUT.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    (OUT / "jobs.txt").write_text("\n".join(jobs[n] for n in want) + "\n", encoding="utf-8")
    for n in want:
        (OUT / n / "final.png").unlink(missing_ok=True)
    rc = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/debug/explore.py"), str(OUT / "jobs.txt"),
                         "--rom", a.rom, "--out", str(OUT), "--cols", "8"]).returncode
    missing = [n for n in want if not (OUT / n / "final.png").exists()]
    for n in want:
        if n not in missing:
            shutil.copyfile(OUT / n / "final.png", SHOTS / f"{n}.png")
    lost = sorted({Path(v[3]).stem for v in textboxes.boxes().values()} - jobs.keys())
    print(f"{len(want) - len(missing)} shots -> {SHOTS.relative_to(ROOT).as_posix()}/; no picture: {missing}; no run: {lost}")
    return int(bool(rc or missing or lost))


if __name__ == "__main__":
    sys.exit(main())
