"""qa.py: did this build pass the emulator QA (phase 8)? Exit 0 only when every part does; about a minute.

    python -X utf8 tools/qa.py            judge what is there
    python -X utf8 tools/qa.py --init     first take new and changed sheets into the manifests (after a run of the tools below)

Its parts, at the same time:
- the build is the one script/, gfx/ and tools/ make now, and boots (emu.py --smoke with tools/routes/boot.txt);
- every line of dialogue stands in its box letter by letter (view.py, from the shots there are);
- cover.py: every line of the script was shown; centre.py: centred texts are centred;
- the reviewers' verdict is ok on every contact sheet: dialogue, screens (tour.py), tables (contest lines, cycle.py, swap.py).
Shots and sheets come from view.py, tour.py, cycle.py and swap.py, verdicts from the skill's vqa.py (docs/visual-qa-brief.md)."""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
ROM = "build/tactics-layer_en.nds"
GATE = [*PY, str(Path(SCRIPTS) / "qa_gate.py")]
# manifest dir: dirs with sheets
MANIFESTS = {"dlg": ["work/qa/dlg/sheets"], "tour": ["work/qa/tour/sheets"],
             "tables": ["work/qa/contest/sheets", "work/qa/cycle/sheets", "work/qa/swap/sheets"]}


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout + p.stderr).strip()


def same_build():
    sys.path.insert(0, str(ROOT / "tools"))
    import build
    if (ROOT / ROM).read_bytes() != build.build(build.ROM.read_bytes()):
        return 1, "build/ is older than the sources: run tools/build.py"
    return 0, "build/ is what the sources make"


def manifest(n):
    return f"work/qa/{n}/manifest.tsv"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--init", action="store_true")
    a = ap.parse_args()
    if a.init:
        bad = 0
        for n, dirs in MANIFESTS.items():
            (ROOT / manifest(n)).parent.mkdir(parents=True, exist_ok=True)
            rc, text = run([*GATE, "init", manifest(n), *dirs, "--glob", "*.png", "--build", ROM])
            print(f"{n}: {text[-300:]}")
            bad |= rc
        return bad
    parts = {
        "build": same_build,
        "smoke": lambda: run([*PY, str(Path(SCRIPTS) / "emu.py"), ROM, "--out", "work/qa/smoke", "--route",
                              "tools/routes/boot.txt", "--smoke"]),
        "dialogue": lambda: run([*PY, "tools/debug/view.py", "all", "--out", "work/qa/dlg", "--check", "--resume"]),
        "contest": lambda: run([*PY, "tools/debug/view.py", "contest", "--out", "work/qa/contest", "--check", "--resume"]),
        "cover": lambda: run([*PY, "tools/cover.py"]),
        "centre": lambda: run([*PY, "tools/centre.py"]),
        **{f"sheets {n}": lambda n=n: run([*GATE, "check", manifest(n), f"work/qa/{n}/verdicts", "--polish", "docs/polish.md"])
           for n in MANIFESTS}}
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for name, (rc, text) in zip(parts, ex.map(lambda f: f(), parts.values())):
            print(f"{'ok  ' if not rc else 'FAIL'} {name}: {text.splitlines()[-1][:200] if text else ''}")
            if rc:
                print("\n".join("     " + x for x in text.splitlines()[-12:]))
            bad += bool(rc)
    print(f"{len(parts) - bad}/{len(parts)} parts passed")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
