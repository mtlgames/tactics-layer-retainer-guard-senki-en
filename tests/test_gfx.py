"""The English pictures: every row of the survey is drawn, and the pictures go in where they belong."""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import art
import build
import gfx

needs_rom = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")


def test_every_row_of_the_survey_is_drawn():
    r = subprocess.run([sys.executable, "-X", "utf8", "tools/gfx.py", "rows"], cwd=ROOT, capture_output=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout


@needs_rom
def test_pictures_go_in():
    fs = art.original()
    labels = gfx.edits(fs)
    new = art.edits(fs, labels)
    assert set(labels) <= set(new)
    for name in art.names():
        pic = art.Picture(fs, name)
        assert len(new[pic.file]) >= len(art.content(fs[pic.file]))
        jp, en = pic.rgba(), art.Picture(fs, name, new).rgba()
        assert jp.shape == en.shape and (jp != en).any(), name


@needs_rom
def test_part_of_a_cell():
    """@15_4-6 is the shout alone, without the sparks that other sprites of the cell draw over it."""
    fs = art.original()
    whole, word = art.Picture(fs, "effect/034/effect@15"), art.Picture(fs, "effect/034/effect@15_4-6")
    assert (len(whole.parts), len(word.parts)) == (11, 3)
    change = np.zeros((*word.size, 4), np.uint8)
    before = word.px.copy()
    word.put(change)
    assert (word.px == before).all()  # nothing drawn, nothing changed


def test_the_lettering_fonts_have_their_licence():
    import_line = re.compile(r'"(\w+)", (?:None|b"\w+")\)')
    used = import_line.findall((ROOT / "tools/letter.py").read_text(encoding="utf-8"))
    listed = (ROOT / "docs/fonts.md").read_text(encoding="utf-8")
    assert used
    for name in used:
        assert (ROOT / f"fonts/ofl/{name}-OFL.txt").is_file() and f"fonts/ofl/{name}.ttf" in listed
