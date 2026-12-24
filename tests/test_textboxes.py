"""The width gate itself: it passes what fits and names what does not."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import script  # noqa: E402
import textboxes  # noqa: E402


@pytest.fixture(scope="module")
def advance():
    return textboxes.advances()


def found(advance, box, en):
    return [m for _, m in textboxes.problems([{"id": "x", "box": box, "jp": "", "en": en}], advance)]


def test_every_box_of_the_script_has_a_row_and_no_row_is_left_over():
    used = {r["box"] for rows in script.load().values() for r in rows} - {"banner"}
    assert used == set(textboxes.boxes())


def test_a_line_that_fits_passes_and_a_wider_one_is_named(advance):
    assert found(advance, "message", "The quick brown fox jumps over") == []
    assert "px, message has 192" in found(advance, "message", "The quick brown fox jumps over the lazy dog")[0]


def test_too_many_lines_are_named(advance):
    assert found(advance, "message", "a[n]b[n]c") == []
    assert found(advance, "message", "a[n]b[n]c[n]d") == ["4 lines, message has 3"]


def test_codes_take_no_width_and_names_the_widest_they_can(advance):
    plain = textboxes.width("Hello, .", 12, advance)
    assert textboxes.width("@s8>Hello, @w24>.", 12, advance) == plain
    assert textboxes.width("Hello, @un>.", 12, advance) == plain + textboxes.HERO
    assert textboxes.width("Hello, %s.", 12, advance) == plain + textboxes.NAME


def test_the_value_of_a_status_line_is_as_wide_as_the_list_it_comes_from(advance):
    room = textboxes.boxes()["msgPursuit1"][0]
    assert found(advance, "msgStatus.effect", "Effect: %s") == []
    label = textboxes.width("Effect, long label: ", 10, advance)
    assert f"{label + room} px" in found(advance, "msgStatus.effect", "Effect, long label: %s")[0]
