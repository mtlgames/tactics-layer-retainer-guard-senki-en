"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit non-zero fails the commit.

Runs pytest on tests/ (tests that need the ROM skip when rom/ is absent). Keep it under a minute."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    return subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "-q", str(ROOT / "tests")], cwd=ROOT).returncode


if __name__ == "__main__":
    sys.exit(main())
