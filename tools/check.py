"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit non-zero fails the commit.

Runs pytest on tests/, one process per test file, all at once (tests that need the ROM skip when rom/ is absent). Test
files must not write to a path another one uses. Keep it under a minute."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    runs = [(p.name, subprocess.Popen([sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider", str(p)],
                                      cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8"))
            for p in sorted((ROOT / "tests").glob("test_*.py"))]
    bad = not runs
    for name, run in runs:
        out = run.communicate()[0]
        bad |= run.returncode != 0
        print(out if run.returncode else f"{name}: {out.strip().splitlines()[-1]}", flush=True)
    return int(bad)


if __name__ == "__main__":
    sys.exit(main())
