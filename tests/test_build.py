"""The dump is the supported one, and the build yields a bootable-shaped NDS image."""
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import check_rom

needs_rom = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")


def test_listing_names_the_dump_the_build_reads():
    lines = [ln for ln in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines() if ln and ln[0] != "#"]
    assert [ROOT / ln.split(None, 1)[1] for ln in lines] == [build.ROM]


def test_wrong_dump_is_refused(tmp_path):
    listing = tmp_path / "rom.sha1"
    listing.write_text("0" * 40 + "  rom.sha1\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        check_rom.check(listing)


@needs_rom
def test_build_keeps_the_header():
    check_rom.check()
    out = build.build(build.ROM.read_bytes())
    assert out[0x0C:0x10] == b"CT6J"
    assert len(out) == 0x4000000
    crc = 0xFFFF
    for b in out[:0x15E]:
        crc ^= b
        for _ in range(8):
            crc = crc >> 1 ^ (0xA001 if crc & 1 else 0)
    assert struct.unpack_from("<H", out, 0x15E)[0] == crc
