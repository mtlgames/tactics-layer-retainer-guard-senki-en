"""tools/review.py reads every id a review finding names, and reports the lines it cannot read."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
try:
    import review
except SystemExit:
    pytest.skip("the translate-retro-game skill is not installed", allow_module_level=True)

KNOWN = ({f"contestdata_{i:03}_intro" for i in range(20)} | {f"judge_{i:03}_intro" for i in range(60)}
         | {f"msgPursuit1_{i:03}" for i in range(121)} | {f"protectordata_{i:03}_desc" for i in range(60)}
         | {f"018_05_{i:03}" for i in range(100)} | {"questiondata_040_answer3"})


@pytest.mark.parametrize("head, want", [
    ("`018_05_071`", ["018_05_071"]),
    ("questiondata_040_answer3", ["questiondata_040_answer3"]),
    ("contestdata_009_intro (same text in 010, 011)", [f"contestdata_{i}_intro" for i in ("009", "010", "011")]),
    ("judge_001_intro (same text in 002-005, 030)", [f"judge_{i}_intro" for i in ("001", "002", "003", "004", "005", "030")]),
    ("msgPursuit1_090, 092 and 094", ["msgPursuit1_090", "msgPursuit1_092", "msgPursuit1_094"]),
    ("protectordata_055_desc to 057_desc", [f"protectordata_{i}_desc" for i in ("055", "056", "057")]),
    ("018_05_071 (not in this pairs file; found at 018_05_080)", ["018_05_071"]),
    ("018_05_071 (Oka, after the apology)", ["018_05_071"]),
    ("018_05_071 (see also 080)", []),
    ("018_05_071, 999", []),
    ("018_05_071 or so 072", []),
    ("no_such_line", []),
])
def test_ids(head, want):
    assert review.ids(head, KNOWN) == want


def test_parse(tmp_path):
    report = tmp_path / "r.md"
    report.write_text("""#### Critical
None. The labels are wrong here:
- 018_05_071, 078 are marked Lisa but are the hero.
#### Important (voice)
- 018_05_001, 002 | jp | why | `New.`
- 018_05_003 needs another look
The same slip is in 018_05_004.
A plain sentence.
#### Minor
- msgPursuit1_090, 092 | jp | why | Stat Boost
- something loose
### Assessment
- 018_05_009 is fine
""", encoding="utf-8")
    out, bad = review.parse(report, KNOWN)
    assert [(f[0], f[1], f[3], f[4]) for f in out] == [
        ("Important", "018_05_001", "New.", "018_05_001"), ("Important", "018_05_002", "New.", "018_05_001"),
        ("Minor", "msgPursuit1_090", "Stat Boost", "msgPursuit1_090"),
        ("Minor", "msgPursuit1_092", "Stat Boost", "msgPursuit1_090")]
    assert [level for level, _ in bad] == ["Important", "Important", "Minor"]


def test_words():
    assert review.words("@w30>......") == review.words("...") == []
    assert review.words("Oh?[n]No!") == review.words("Oh, no.") != review.words("Oh, yes.")
