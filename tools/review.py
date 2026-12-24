"""review.py: run the read-only reviews of the translation and collect what they found.

    python -X utf8 tools/review.py batches b001-b005 b006-b010 ..   one review per group -> work/review/<group>.md
    python -X utf8 tools/review.py story [CHAPTER ..]               every chapter without a current verdict, or those named
    python -X utf8 tools/review.py fixed [CHAPTER ..]               after `batches.py fix`: a chapter whose text changed since its
                                                                    verdict counts as fixed once every Critical and Important line of
                                                                    its report reads as suggested; one named here in any wording
    python -X utf8 tools/review.py findings FILE.md ..           Critical and Important as `id<TAB>English`, to edit and give to
                                                                    `batches.py fix`; the Minors go to docs/polish.md
    python -X utf8 tools/review.py check                            phase 6 is done: the script passes the lint, every graphics row is
                                                                    drawn, every batch has a report whose Critical and Important lines
                                                                    were changed since, every chapter's story verdict is ok or fixed
Options: --jobs N reviews at once (4), --agent SPEC (docs/decisions.md D-review; default claude:claude-opus-5-6:high)

A review is one run of the skill's review_agent.py: it can only read. Reports are kept, so a finished review isn't run again
unless its report is deleted; a story report becomes a verdict in work/qa/story/verdicts."""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work" / "review"
STORY = ROOT / "work" / "qa" / "story"
POLISH = ROOT / "docs" / "polish.md"
SCRIPTS = Path(SKILL) / "scripts"
AGENT = "claude:claude-opus-5-6:high"
TABLES = 28  # work/tl/t001-t028.tsv: the first wave (names, items, skills, menus, quizzes), numbered apart from the dialogue
PROMPT = "Repo: {root}. Read {brief} and follow it. Your file: {file}. Your final message is the report."


def py(*args, **kw):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT, encoding="utf-8", **kw)


def review(agent, brief, file, report):
    """One review; True if there is a report at the end."""
    if report.exists() and "### Assessment" in report.read_text(encoding="utf-8"):
        print(f"{report.name}: already there", flush=True)
        return True
    prompt = PROMPT.format(root=ROOT.as_posix(), brief=brief, file=file.relative_to(ROOT).as_posix())
    r = py(SCRIPTS / "review_agent.py", agent, "--out", report, input=prompt, capture_output=True)
    good = r.returncode == 0 and report.exists() and "### Assessment" in report.read_text(encoding="utf-8")
    print(f"{report.name}: {summary(report) if good else 'FAILED ' + (r.stderr or r.stdout)[-300:]}", flush=True)
    return good


def findings(report):
    """[(severity, id, note, English)] of a report."""
    out, level = [], None
    for line in report.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            m = re.match(r"#+ *(Critical|Important|Minor)", line)
            level = m[1] if m else None
        elif level and (m := re.match(r"[-*] +`?(\w+)`? *\|(.*)", line)):
            parts = [p.strip() for p in m[2].split(" | ")]
            out.append((level, m[1], " | ".join(parts[:-1]), parts[-1].strip("`")))
    return out


def summary(report):
    n = [f[0] for f in findings(report)]
    return ", ".join(f"{n.count(k)} {k}" for k in ("Critical", "Important", "Minor"))


def group(spec):
    a, _, b = spec.partition("-")
    return [f"{a[0]}{i:03}" for i in range(int(a[1:]), int((b or a)[1:]) + 1)]


def refresh(gate, manifest):
    """The chapter files and their manifest as the script is now."""
    py("tools/batches.py", "chapters", check=True, stdout=subprocess.DEVNULL)
    py(gate, "init", manifest, STORY / "chapters", "--glob", "*.txt", check=True, stdout=subprocess.DEVNULL)


def todo_chapters(gate, manifest):
    out = py(gate, "todo", manifest, STORY / "verdicts", "--size", "1000", capture_output=True).stdout
    return [line.split("\t")[0] for line in out.splitlines() if "\t" in line]


def fixed(names):
    import batches

    manifest, gate = STORY / "manifest.tsv", SCRIPTS / "qa_gate.py"
    refresh(gate, manifest)
    plain = lambda s: " ".join(s.replace("[n]", " ").split())
    now = {k: plain(e["en"]) for k, e in batches.index().items()}
    bad = 0
    for name in names or todo_chapters(gate, manifest):
        report = STORY / "reports" / f"{name}.md"
        if not report.exists():
            print(f"{name}: no report, run `review.py story {name}`")
            bad = 1
            continue
        major = [f for f in findings(report) if f[0] != "Minor"]
        left = [] if names else [key for _, key, _, en in major if now.get(key) != plain(en)]
        if left:
            print(f"{name}: not as suggested: {' '.join(left)} (name the chapter if they are settled)")
            bad = 1
            continue
        verdict = f"{name}\tfixed\t{len(major)} Critical/Important lines and the Minors applied\n"
        (STORY / "verdicts" / f"{name}.tsv").write_text(verdict, encoding="utf-8", newline="\n")
        print(f"{name}: fixed")
    return bad


def check():
    import batches

    bad = []
    lint, rows = py("tools/batches.py", "lint", capture_output=True), py("tools/gfx.py", "rows", capture_output=True)
    for r, what in ((lint, "lint"), (rows, "graphics rows")):
        if r.returncode:
            bad.append(f"{what}: {(r.stdout or r.stderr).strip().splitlines()[-1]}")
    reports = [p for p in OUT.glob("*.md") if re.fullmatch(r"([bt])\d+-\1\d+", p.stem)]
    want = {p.stem for p in batches.existing()} | {f"t{i:03}" for i in range(1, TABLES + 1)}
    if missing := want - {b for p in reports for b in group(p.stem)}:
        bad.append(f"no review: {' '.join(sorted(missing))}")
    now = {k: batches.digest(e["en"]) for k, e in batches.index().items()}
    for p in reports:
        seen = dict(line.split("\t") for line in (OUT / f"{p.stem}.txt.hashes").read_text(encoding="utf-8").splitlines())
        for level, key, note, _ in findings(p):
            if level != "Minor" and now[key] == seen.get(key):
                bad.append(f"{p.stem}: {level} not handled: {key} {note[:80]}")
    manifest, gate = STORY / "manifest.tsv", SCRIPTS / "qa_gate.py"
    refresh(gate, manifest)
    story = py(gate, "check", manifest, STORY / "verdicts", capture_output=True)
    if story.returncode:
        bad.append(f"story pass:\n{(story.stdout + story.stderr).strip()[-1500:]}")
    print("\n".join(bad) or f"phase 6 done: {len(now)} entries, {len(reports)} batch reviews, story pass ok")
    return int(bool(bad))


def main():
    ap =argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["batches", "story", "findings", "fixed", "check"])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--agent", default=AGENT)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == "check":
        return check()
    if a.cmd == "fixed":
        return fixed(a.names)
    if a.cmd == "findings":
        polish = POLISH.read_text(encoding="utf-8")
        for name in a.names:
            for level, key, note, en in findings(Path(name)):
                if level != "Minor":
                    print(f"# {level}: {note}\n{key}\t{en}")
                elif f"- {key} |" not in polish and f"] {key} |" not in polish:
                    polish += f"- [ ] {key} | {note} | {en}\n"
        POLISH.write_text(polish, encoding="utf-8", newline="\n")
        return 0
    if a.cmd == "batches":
        jobs = []
        for spec in a.names:
            file = OUT / f"{spec}.txt"
            if not file.exists():
                py("tools/batches.py", "pairs", *group(spec), "--out", file, check=True, stdout=subprocess.DEVNULL)
            jobs.append(("docs/reviewer-brief.md", file, OUT / f"{spec}.md"))
    else:
        manifest, gate = STORY / "manifest.tsv", SCRIPTS / "qa_gate.py"
        refresh(gate, manifest)
        names = a.names or todo_chapters(gate, manifest)
        (STORY / "reports").mkdir(exist_ok=True)
        jobs = [("docs/story-reviewer-brief.md", STORY / "chapters" / f"{n}.txt", STORY / "reports" / f"{n}.md") for n in names]
        for _, _, report in jobs:
            report.unlink(missing_ok=True)  # it judged an older text
    with ThreadPoolExecutor(a.jobs) as pool:
        good = list(pool.map(lambda j: review(a.agent, *j), jobs))
    if a.cmd == "story":
        (STORY / "verdicts").mkdir(exist_ok=True)
        for (_, _, report), g in zip(jobs, good):
            if g:
                py(gate, "verdict", report, STORY / "verdicts" / f"{report.stem}.tsv")
    return int(not all(good))


if __name__ == "__main__":
    sys.exit(main())
