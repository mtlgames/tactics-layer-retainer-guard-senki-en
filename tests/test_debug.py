"""The debug tool's lists agree with each other. The emulator proof is tools/debug/check.py."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEBUG = ROOT / "tools" / "debug"
NUMBERED = re.compile(r"(story|battle|contest)_\d+(_\d+)*$")


def rows():
    lines = (DEBUG / "scenes.tsv").read_text(encoding="utf-8").splitlines()
    return [l.split("\t") for l in lines if l and l[0] != "#"]


def named():
    """{scene: frames} of warp.lua's SCENES table."""
    text = (DEBUG / "warp.lua").read_text(encoding="utf-8")
    body = text[text.index("local SCENES = {"):]
    return dict(re.findall(r"^  (\w+) = \{.*?frames = (\d+)", body[:body.index("\n}")], re.M))


def test_scene_list_format():
    r = rows()
    assert len({x[0] for x in r}) == len(r)
    for name, flag, frames in r:
        assert re.fullmatch(r"[0-9A-F]{8}=[0-9A-F]{2}", flag), name
        assert int(frames) >= 700, name


def test_every_menu_scene_is_listed_and_proven():
    menus = {n: f for n, _, f in rows() if not NUMBERED.match(n)}
    assert menus == named()
    proofs = set(re.findall(r"^  (\w+) = ", (DEBUG / "proofs.lua").read_text(encoding="utf-8"), re.M))
    assert proofs == set(menus)


def test_every_stage_contest_and_chapter_is_listed():
    names = {x[0] for x in rows()}
    assert {f"battle_{s:02d}" for s in range(72)} <= names
    assert {f"contest_{c:02d}" for c in range(1, 30)} <= names
    assert {f"story_{n:03d}" for n in range(1, 21)} <= names


def test_save_cases_fit_the_name_fields():
    sys.path.append(str(ROOT / "tools"))
    sys.path.append(str(DEBUG))
    import save
    for args in save.CASES.values():
        for opt in ("--hero", "--team"):
            if opt in args:
                assert len(args[args.index(opt) + 1].encode("cp932")) < save.NAME
