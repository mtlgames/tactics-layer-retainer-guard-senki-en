"""setup_check.py: phase 0's check. Builds, then runs the skill's doctor.py with the guard canary and the boot smoke run.

Exits non-zero if the build or any doctor line fails. One script because the doctor's --smoke command needs nested quotes."""
import subprocess
import sys
from pathlib import Path

from skill import SCRIPTS

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-X", "utf8"]


def main():
    build = subprocess.run([*PY, "tools/build.py"], cwd=ROOT)
    if build.returncode:
        return build.returncode
    scripts = SCRIPTS.replace("\\", "/")
    smoke = (f'python -X utf8 "{scripts}/emu.py" build/tactics-layer_en.nds --out work/qa/smoke '
             "--route tools/routes/boot.txt --smoke")
    return subprocess.run([*PY, f"{scripts}/doctor.py", ".", "--guard", "--smoke", smoke], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
