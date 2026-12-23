"""Every LZ11 file of the dump, decompressed and compressed again, comes back byte for byte."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import lz11
import nitro
import repack
import unpack


def same(item):
    name, stored = item
    return None if lz11.compress(nitro.lz11(stored)) == stored else name


@pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")
def test_every_compressed_file_recompresses_to_itself():
    rom = ndspy.rom.NintendoDSRom(build.ROM.read_bytes())
    packed = [(n, d) for n, d in unpack.files(rom).items() if repack.is_lz(n, d)]
    assert len(packed) == 3078
    packed.sort(key=lambda x: -len(x[1]))
    with ProcessPoolExecutor(max(1, min(10, (os.cpu_count() or 2) // 2))) as pool:
        assert [n for n in pool.map(same, packed, chunksize=8) if n] == []


def test_edge_cases_round_trip():
    for d in (b"", b"a", b"ab" * 2, bytes(70000), bytes(range(256)) * 20, b"abc" * 100 + b"xyz"):
        assert nitro.lz11(lz11.compress(d)) == d
