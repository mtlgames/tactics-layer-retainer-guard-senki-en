"""check.py [--all-text] [--resume]: prove the debug tool on the current build. Exit 0 only when all of it holds.

1. build the ROM (tools/build.py)
2. save.py --cases: the edited saves
3. scene_states.py regen: every scene of scenes.tsv from a cold boot, flag and proof shot; then each edited save loads in
   the game and reaches the town
4. view.py: one line of every kind in the game's own box (--all-text: all 18,509)

Logs: work/qa/debug_check/. States and proof shots: work/states/."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]
import save  # noqa: E402
from skill import SCRIPTS  # noqa: E402

ROM = ROOT / "build" / "tactics-layer_en.nds"
LOGS = ROOT / "work" / "qa" / "debug_check"
SAVED_TOWN = "10000518=43"  # scenario 67, where save.py saves
SAMPLE = ["000", "070_01_001", "001_01_013", "005_01_068", "023_03_247", "052_02_004", "072_01_008", "119", "122_01", "193"]


def step(name, args):
    t = time.time()
    log = LOGS / f"{name}.log"
    with open(log, "w", encoding="utf-8") as f:
        rc = subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT).returncode
    print(f"{'ok  ' if rc == 0 else 'FAIL'} {name} ({time.time() - t:.0f} s) {log.relative_to(ROOT)}", flush=True)
    if rc:
        print("\n".join(log.read_text(encoding="utf-8", errors="replace").splitlines()[-15:]))
    return rc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all-text", action="store_true")
    ap.add_argument("--resume", action="store_true", help="skip scenes whose state is newer than the ROM")
    a = ap.parse_args()
    LOGS.mkdir(parents=True, exist_ok=True)
    if step("build", ["tools/build.py"]):
        return 1
    bad = step("saves", ["tools/debug/save.py", "--cases", "--rom", ROM])
    bad += step("scenes", [Path(SCRIPTS) / "scene_states.py", "regen", "tools/debug/scenes.tsv", "--rom", ROM, "--warp",
                           "tools/debug/warp.lua", "--out", "work/states", "--jobs", "10", "--sav-cases", "work/saves/*.dsv",
                           "--sav-route", save.LOAD, "--sav-flag", SAVED_TOWN, *(["--resume"] if a.resume else [])])
    bad += step("viewer", ["tools/debug/view.py", *(["all"] if a.all_text else SAMPLE), "--rom", ROM, "--out",
                           "work/qa/view" if a.all_text else "work/qa/view_sample"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
