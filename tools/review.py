"""review.py: run the read-only reviews of the translation and collect what they found.

    python -X utf8 tools/review.py batches b001-b005 b006-b010 ..   one review per group -> work/review/<group>.md
    python -X utf8 tools/review.py story [CHAPTER ..]               every chapter without a current verdict, or those named
    python -X utf8 tools/review.py fixed [CHAPTER ..]               after `batches.py fix`: a chapter whose text changed since its
                                                                    verdict counts as fixed once every Critical and Important line of
                                                                    its report reads as suggested; one named here in any wording.
                                                                    Other lines may differ from the text the report judged in
                                                                    punctuation only; else the chapter needs `story` again
    python -X utf8 tools/review.py findings FILE.md ..           Critical and Important as `id<TAB>English`, to edit and give to
                                                                    `batches.py fix`; the Minors go to docs/polish.md. Lines it cannot
                                                                    read go to stderr, and fail it under Critical or Important
    python -X utf8 tools/review.py check                            phase 6 is done: the script passes the lint, every graphics row is
                                                                    drawn, every batch has a report whose Critical and Important lines
                                                                    were all read and changed since, every chapter's story verdict is ok
                                                                    or fixed
Options: --jobs N reviews at once (4), --agent SPEC (docs/decisions.md D8; default claude:claude-opus-5-6:high)

A review is one run of the skill's review_agent.py: it can only read. Reports are kept, so a finished review isn't run again
unless its report is deleted; a story report becomes a verdict in work/qa/story/verdicts."""
import argparse
import hashlib
import re
import shutil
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
# Lines under Critical or Important that are remarks: {report: {first id on the line: how it was settled}}
NOTES = {
    "b001-b005": {"006_07_101": "the girls' other \"Doc\" lines: all say Doctor now"},
    "b021-b025": {"003_04_185": "the heading of the findings under it"},
    "b031-b035": {"001_03_186": "the same"},
    "b046-b050": {"001_03_186": "the same"},
    "b111-b115": {"118_06_021": "\"Dr. Seyama\" stays there: the next line plays on \"doctor\""},
    "t021-t024": {"questiondata_054_answer3": "a warning about the fix of 040: both still say Friday"},
}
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


def ids(head, known):
    """The ids a finding's first column names, [] if any part of it is unclear: `X`, `X, 092, 094`, `X to 059_desc`,
    `X (same text in 010, 012-014)`. A short number stands for the last three-digit number of the id before it. Another
    note in brackets may name other lines only if it says "not in"."""
    m = re.fullmatch(r"(\w+)([^()]*)(?:\((.*)\))?", re.sub(r"[`*]", "", head).strip())
    if not m:
        return []
    rest, note = m[2], m[3] or ""
    if note.startswith("same"):
        rest += ", " + re.sub(r"^same\b[a-z ]*", "", note)
    elif re.search(r"\d{3}", note) and not note.startswith("not in"):
        return []
    out = [m[1]]
    for sep, word in re.findall(r"([^\w]*(?:\b(?:to|and)\b)?[^\w]*)(\w+)", rest):
        sep = sep.strip()
        if sep not in (",", "/", "and", ", and", "to", "-", "\u2013"):
            return []
        a = re.fullmatch(r"(.*_)(\d{3})((?:_\D\w*)?)", out[-1])
        b = re.fullmatch(r"(\d{3})((?:_\D\w*)?)", word)
        if word in known:
            full = word
        elif a and b:
            full = a[1] + b[1] + (b[2] or a[3])
        else:
            return []
        if sep in ("to", "-", "\u2013"):
            z = re.fullmatch(r"(.*_)(\d{3})((?:_\D\w*)?)", full)
            if not (a and z and (a[1], a[3]) == (z[1], z[3])):
                return []
            out += [f"{a[1]}{i:03}{a[3]}" for i in range(int(a[2]) + 1, int(z[2]))]
        out.append(full)
    return out if set(out) <= known else []


def parse(report, known=None):
    """([(severity, id, note, English, the finding's first id)], [(severity, text) of every bullet, and every line that names a
    string, that could not be read as a finding]). After a "None." such lines are remarks; NOTES holds the others that ask
    for nothing."""
    if known is None:
        import batches
        known = set(batches.index())
    out, bad, level, none = [], [], None, False
    for line in report.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            m = re.match(r"#+ *(Critical|Important|Minor)", line)
            level, none = m[1] if m else None, False
            continue
        text = re.sub(r"^\s*[-*] +", "", line)
        if not level or not text.strip():
            continue
        if re.match(r"\W*none\W*($|\.)", text, re.I):
            none = True
            continue
        head, bar, tail = text.partition("|")
        if text != line and bar and (keys := ids(head, known)):
            parts = [p.strip() for p in tail.split(" | ")]
            out += [(level, key, " | ".join(parts[:-1]), parts[-1].strip("`"), keys[0]) for key in keys]
        elif not none:
            named = [w for w in re.findall(r"\w+", text) if w in known]
            if (text != line or named) and not (named and named[0] in NOTES.get(report.stem, {})):
                bad.append((level, f"{report.stem}: {level} line not understood: {text[:100]}"))
    return out, bad


def unread(report):
    """The Critical and Important lines nobody can act on through this tool: a gate must not pass over them."""
    return [text for level, text in parse(report)[1] if level != "Minor"]


def findings(report):
    return parse(report)[0]


def summary(report):
    n, bad = [f[0] for f in findings(report)], unread(report)
    return ", ".join(f"{n.count(k)} {k}" for k in ("Critical", "Important", "Minor")) + (f", {len(bad)} NOT UNDERSTOOD" if bad else "")


def plain(en):
    return " ".join(en.replace("[n]", " ").split())


def words(en):
    """The English without codes and punctuation: what a reader hears."""
    return re.findall(r"\w+", re.sub(r"@\w+>", " ", plain(en)).lower())


def chapter_text(path):
    """{id: English} of a chapter file."""
    return dict(re.findall(r"^>> (\S+) \|.*\n   (.*)$", path.read_text(encoding="utf-8"), re.M))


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
    now = {k: plain(e["en"]) for k, e in batches.index().items()}
    bad = 0
    for name in names or todo_chapters(gate, manifest):
        report, read = STORY / "reports" / f"{name}.md", STORY / "reports" / f"{name}.txt"
        if not (report.exists() and read.exists()):
            print(f"{name}: no report with the text it judged, run `review.py story {name}`")
            bad = 1
            continue
        found = findings(report)
        major = [f for f in found if f[0] != "Minor"]
        left = [] if names else [key for _, key, _, en, _ in major if now.get(key) != plain(en)]
        asked, was = {f[1] for f in found}, chapter_text(read)
        fresh = chapter_text(STORY / "chapters" / f"{name}.txt")
        other = [k for k, en in fresh.items() if k not in asked and words(en) != words(was.get(k, ""))]
        problems = unread(report)
        if left:
            problems.append(f"not as suggested: {' '.join(left)} (name the chapter if they are settled)")
        if other:
            problems.append(f"changed, but not in the report: {' '.join(other)} (run `review.py story {name}`)")
        if problems:
            print("\n".join(f"{name}: {p}" for p in problems))
            bad = 1
            continue
        # The gate dates a verdict by its content: the same words again would stay as old as the first time
        text = hashlib.sha1((STORY / "chapters" / f"{name}.txt").read_bytes()).hexdigest()[:10]
        verdict = f"{name}\tfixed\t{len(major)} Critical/Important lines and the Minors applied; text {text}\n"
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
    now = {k: e["en"] for k, e in batches.index().items()}
    for p in reports:
        seen = dict(line.split("\t") for line in (OUT / f"{p.stem}.txt.hashes").read_text(encoding="utf-8").splitlines())
        bad += unread(p)
        for level, key, note, en, first in findings(p):
            old = seen.get(key, seen.get(first))  # a pairs file shows a repeated text once, under its first id
            if level != "Minor" and (batches.digest(now[key]) == old if old else plain(now[key]) != plain(en)):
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
        polish, lost = POLISH.read_text(encoding="utf-8"), False
        for name in a.names:
            found, bad = parse(Path(name))
            for level, text in bad:
                print(text, file=sys.stderr)
                lost |= level != "Minor"
            for level, key, note, en, _ in found:
                if level != "Minor":
                    print(f"# {level}: {note}\n{key}\t{en}")
                elif f"- {key} |" not in polish and f"] {key} |" not in polish:
                    polish += f"- [ ] {key} | {note} | {en}\n"
        POLISH.write_text(polish, encoding="utf-8", newline="\n")
        return int(lost)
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
        for _, chapter, report in jobs:
            report.unlink(missing_ok=True)  # it judged an older text
            shutil.copyfile(chapter, report.with_suffix(".txt"))  # what this one judges, for `fixed`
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
