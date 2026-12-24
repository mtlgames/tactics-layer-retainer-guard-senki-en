"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit non-zero fails the commit.

Several jobs at once, each in its own process:
- every test of tests/ (tests that need the ROM skip when rom/ is absent; the files of WHOLE run in one piece, because
  their tests share a build). A test must not write to a path another one uses: take pytest's tmp_path. Keep it under a
  minute: split a test that takes long;
- `batches.py lint`: codes, glossary, wrapping, and English for every line;
- `textboxes.py`: every line fits its box. Its shots are not in git, so a clone without work/qa/shots skips it;
- docs/polish.md: every finding ticked.
What the finished image changes against the original is tests/test_changes.py; the pictures' survey is tests/test_gfx.py."""
import ctypes
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = [sys.executable, "-X", "utf8"]
PYTEST = PYTHON + ["-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider"]
WHOLE = ("tests/test_changes.py",)
ROM = ROOT / "rom" / "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds"


def free_gb():
    """Memory that can still be claimed (Windows; elsewhere a guess that does not limit)."""
    if os.name != "nt":
        return 16
    status = (ctypes.c_uint64 * 8)()  # MEMORYSTATUSEX: length and load, then total and free: memory, page file, addresses
    ctypes.cast(status, ctypes.POINTER(ctypes.c_uint32))[0] = 64
    ctypes.windll.kernel32.GlobalMemoryStatusEx(status)
    return status[4] / 2 ** 30


# A test holds a few copies of the 64 MB image, 1 GB at worst; other projects' runs may share the machine
WORKERS = max(1, min(6, (os.cpu_count() or 4) // 2, int(free_gb())))


def run(cmd):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, time.time() - t


def lint_jobs():
    """({name: command}, [what is skipped and why])."""
    if not ROM.is_file():
        return {}, ["lint and boxes: no dump in rom/"]
    jobs, skipped = {"lint": PYTHON + ["tools/batches.py", "lint"]}, []
    if (ROOT / "work/qa/shots").is_dir():
        jobs["boxes"] = PYTHON + ["tools/textboxes.py"]
    else:
        skipped.append("boxes: no work/qa/shots (tools/debug/marker.py, then boxshots.py)")
    return jobs, skipped


def unticked():
    lines = (ROOT / "docs/polish.md").read_text(encoding="utf-8").splitlines()
    return [f"docs/polish.md:{n}: {line}" for n, line in enumerate(lines, 1) if line.lstrip().startswith("- [ ]")]


def main():
    rc, out, _ = run(PYTEST + ["--collect-only", "tests"])
    ids = [line.strip() for line in out.splitlines() if "::" in line and not line.startswith(("ERROR", "FAILED"))]
    if rc or not ids:
        print(out)
        return 1
    jobs, notes = lint_jobs()
    for t in dict.fromkeys(next((w for w in WHOLE if i.startswith(w)), i) for i in ids):
        jobs[t] = PYTEST + [t]
    with ThreadPoolExecutor(WORKERS) as ex:
        runs = list(zip(jobs, ex.map(run, jobs.values())))
    failed = [(t, out) for t, (rc, out, _) in runs if rc]
    skipped = sum(" skipped" in out.splitlines()[-1] for _, (rc, out, _) in runs if not rc and out)
    for t, out in failed:
        print(f"==== {t}\n{out}")
    for note in notes:
        print(f"skipped: {note}")
    open_ = unticked()
    print("\n".join(open_))
    slow, (_, _, took) = max(runs, key=lambda r: r[1][2])
    print(f"{len(ids)} tests and {len(jobs)} jobs: {len(failed)} failed, {skipped} skipped, {len(open_)} open in docs/polish.md; "
          f"slowest {took:.0f} s, {slow}")
    return int(bool(failed or open_))


if __name__ == "__main__":
    sys.exit(main())
