"""tools/batches.py: what this game's adapter adds. The shared part is tested in the skill it comes from."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import batches  # noqa: E402
import script  # noqa: E402


def entry(jp, box="message", speaker="リサ", id_="001_01_000", en=""):
    return {"id": id_, "speaker": speaker, "box": box, "jp": jp, "en": en}


def found(jp, en, terms=(), box="message"):
    return batches.problems(entry(jp, box), en, list(terms))


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A script of its own; the real one is not touched."""
    for name, value in dict(ROOT=tmp_path, TL=tmp_path / "work/tl", SCRIPT=tmp_path / "script",
                            GLOSSARY=tmp_path / "glossary.md").items():
        monkeypatch.setattr(batches, name, value)
    monkeypatch.setattr(script, "SCRIPT", tmp_path / "script")
    script.dump("msg/namelist", [entry("リサ", "namelist", None, "namelist_002", "Lisa")])
    long = "ずっと前から待っていたのに、もう来ないかと思ったよ。"
    script.dump("scenario/scenario001", [entry(long, id_="a"), entry("え？", id_="b"), entry("え？", id_="c"), entry(long, id_="d"),
                                         entry(long, id_="e", speaker="ユウ"), entry("……", id_="f")])
    return tmp_path


def test_codes_must_survive_and_breaks_are_free():
    assert found("待って@w30>……[n]リサ", "Wait...@w30> Lisa") == []
    assert "control codes differ" in found("待って@w30>……", "Wait...")[0]


def test_an_at_sign_and_an_ordinal_after_a_name_are_refused():
    assert any("unencodable" in p for p in found("はい", "me@home"))
    assert any("ordinal" in p for p in found("%d回目", "The %dth time", box="msgData"))


def test_honorific_after_a_glossary_name():
    terms = [(["結花"], ["Yuka"], [])]
    assert found("結花さん", "Yuka-san!", terms) == []
    assert found("結花さん", "Yuka!", terms) == ["honorific さん needs -san"]


def test_wrap_fits_the_box_and_leaves_no_orphan():
    e = entry("x")
    out = batches.wrap(e, "I have been waiting for such a long time that I thought you were never going to come at all, you.")
    assert out.count(script.NL) == 2 and batches.width_problems(e, out) == []
    assert len(out.split(script.NL)[-1]) > 6
    assert batches.wrap(e, "One[n]two three") == "One[n]two three"


def test_codes_count_against_the_63_bytes_of_a_line():
    e = entry("x")
    en = "@w30>@w30>@w30>@w30>@w30>@w30>@w30>@w30>Tactics are for the winners, you see"
    out = batches.wrap(e, en)
    assert out.count(script.NL) == 1 and batches.width_problems(e, out) == []


def test_a_choice_keeps_its_buttons():
    e = entry("はい[n]いいえ", "choice")
    assert batches.wrap(e, "Yes[n]No") == "Yes[n]No"
    assert any("list has 1 lines" in p for p in batches.problems(e, "Yes No", []))


def test_repeated_lines_are_translated_once_and_short_ones_each_time(repo):
    batches.split(3500)
    rows = batches.read_tsv(repo / "work/tl/b001.tsv")
    assert [r[0] for r in rows] == ["a", "b", "c", "e", "f"]  # d repeats a; e is another speaker; f needs "..."
    assert rows[0][1] == "Lisa"
    batches.merge({"a": "I waited."}, False)
    en = {r["id"]: r["en"] for r in json.loads((repo / "script/scenario/scenario001.json").read_text(encoding="utf-8"))}
    assert (en["a"], en["d"], en["e"]) == ("I waited.", "I waited.", "")
    batches.merge({"a": "I was waiting."}, True)
    assert batches.index()["d"]["en"] == "I was waiting."
    batches.merge({"d": "Still here."}, True)
    batches.split(3500)
    assert len(batches.existing()) == 1  # nothing new to translate
