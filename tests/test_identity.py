"""Unpack, then repack with no edits: code and the whole image come back byte for byte (LZ11 files: test_lz11.py)."""
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import repack
import unpack

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")
CODE = ["arm9", "ov0", "ov1", "ov2"]


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def rom(orig):
    return ndspy.rom.NintendoDSRom(orig)


def test_image_repacks_to_itself(orig, rom):
    """Every plain file, all code and some LZ11 files go through the same calls an edit uses."""
    stored = unpack.files(rom)
    files = {n: d for n, d in stored.items() if not repack.is_lz(n, d)}
    some_lz = [n for n, d in stored.items() if repack.is_lz(n, d) and len(d) < 3000][:20]
    assert len(some_lz) == 20
    files |= {n: repack.get_file(rom, n) for n in some_lz}
    code = {n: repack.get_code(rom, n) for n in CODE}
    fresh = ndspy.rom.NintendoDSRom(orig)
    for n, d in code.items():  # each module on its own, so a failure names it
        repack.set_code(fresh, n, d)
        assert repack.stored_code(fresh, n) == repack.stored_code(rom, n), n
    assert repack.repack(orig, files, code) == orig  # the dump's SHA-1 is checked by check_rom


def test_edited_files_and_code_read_back(orig, rom):
    """Grow the first named file (every other one moves), edit an LZ11 file and one byte of each code module."""
    before = unpack.files(rom)
    first = rom.filenames.filenameOf(rom.sortedFileIds[3])
    lz = next(n for n, d in before.items() if repack.is_lz(n, d) and n != first)
    files = {first: before[first] + bytes(5000), lz: repack.get_file(rom, lz)[::-1]}
    code = {}
    for n in CODE:
        d = bytearray(repack.get_code(rom, n))
        d[-0x100] ^= 0xFF
        code[n] = bytes(d)
    new = ndspy.rom.NintendoDSRom(repack.repack(orig, files, code))
    after = unpack.files(new)
    assert after.keys() == before.keys()
    assert {n for n in after if after[n] != before[n]} == set(files)
    assert all(repack.get_file(new, n) == d for n, d in files.items())
    assert all(repack.get_code(new, n) == d for n, d in code.items())
    assert struct.unpack_from("<I", new.arm9, repack.ARM9_END)[0] == new.arm9RamAddress + len(new.arm9)
    for i, o in new.loadArm9Overlays().items():
        assert o.compressed and o.compressedSize == len(new.files[i])


def test_code_of_another_length_is_refused(orig):
    with pytest.raises(ValueError):
        repack.repack(orig, code={"ov1": b"\0" * 100})
