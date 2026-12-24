"""tools/marks.py and tools/stamp.py: no emotion mark reaches the text, no button letter loses a stroke at three quarters."""
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import gfx
import marks
import stamp
import unpack

pytestmark = pytest.mark.skipif(not unpack.ROM.is_file(), reason="no dump in rom/")


@pytest.fixture(scope="module")
def fs():
    return unpack.files(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))


def test_no_mark_reaches_the_text(fs):
    new = marks.edits(fs)
    assert new
    for name, d in new.items():
        pic, cells = gfx.names_of(fs, name[4:-5])
        assert marks.reach(gfx.Bank(fs[pic], fs[cells]), d) == marks.TEXT[0] - 1, name
        assert len(d) == len(fs[name])


def test_button_letters_keep_their_strokes(fs):
    font = gfx.fonts(fs)["small"]
    for text in {r["text"] for r in gfx.labels() if r["font"] == "stamp"}:
        for n, words in enumerate(text.split("|")):
            y = stamp.FIRST + n * stamp.PITCH - 2 - font.top
            hurt = {c: stamp.damage(g, x, y) for c, (g, x) in zip(words.replace(" ", ""), stamp.line(font, words, y))}
            assert max(hurt.values()) <= 3, (words, hurt)
