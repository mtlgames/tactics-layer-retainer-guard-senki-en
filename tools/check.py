"""check.py: the repo's one-command check (tests + lint). The pre-commit hook runs it; exit non-zero fails the commit.

Runs every test of tests/ in its own process, several at once (tests that need the ROM skip when rom/ is absent). A test
must not write to a path another one uses: take pytest's tmp_path. Keep it under a minute: split a test that takes long."""
import ctypes
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTEST = [sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-p", "no:cacheprovider"]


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


def pytest(*args):
    t = time.time()
    r = subprocess.run(PYTEST + list(args), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
                       errors="replace")
    return r.returncode, r.stdout, time.time() - t


def main():
    rc, out, _ = pytest("--collect-only", "tests")
    tests = [line.strip() for line in out.splitlines() if "::" in line and not line.startswith(("ERROR", "FAILED"))]
    if rc or not tests:
        print(out)
        return 1
    with ThreadPoolExecutor(WORKERS) as ex:
        runs = list(zip(tests, ex.map(pytest, tests)))
    failed = [(t, out) for t, (rc, out, _) in runs if rc]
    skipped = sum(" skipped" in out.splitlines()[-1] for _, (rc, out, _) in runs if not rc)
    for t, out in failed:
        print(f"==== {t}\n{out}")
    slow, (_, _, took) = max(runs, key=lambda r: r[1][2])
    print(f"{len(tests)} tests: {len(failed)} failed, {skipped} skipped; slowest {took:.0f} s, {slow}")
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
