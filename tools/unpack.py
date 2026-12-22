"""unpack.py [ROM] [OUT]: unpack a ROM for reading (default: the original dump into work/unpack).

    OUT/fs/...            every file of the filesystem, as stored
    OUT/code/<name>_<ram address>.bin   the ARM9 sections and the three overlays, decompressed

Read-only analysis: nothing here goes back into a build. tools/armdis.py and tools/nitro.py read this folder."""
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds"


def names(folder, prefix=""):
    for i, n in enumerate(folder.files):
        yield folder.firstID + i, prefix + n
    for n, sub in folder.folders:
        yield from names(sub, f"{prefix}{n}/")


def files(rom):
    """{path: bytes} of every named file."""
    return {n: bytes(rom.files[i]) for i, n in names(rom.filenames)}


def code(rom):
    """[(name, RAM address, bytes)] of the ARM9 sections and overlays, decompressed."""
    out = [("arm9", s.ramAddress, bytes(s.data)) for s in rom.loadArm9().sections]
    return out + [(f"ov{i}", o.ramAddress, bytes(o.data)) for i, o in rom.loadArm9Overlays().items()]


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROM
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "work" / "unpack"
    rom = ndspy.rom.NintendoDSRom(src.read_bytes())
    fs = files(rom)
    for n, d in fs.items():
        p = out / "fs" / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(d)
    (out / "code").mkdir(parents=True, exist_ok=True)
    for n, a, d in code(rom):
        (out / "code" / f"{n}_{a:08x}.bin").write_bytes(d)
    print(f"{len(fs)} files, {len(code(rom))} code sections -> {out}")


if __name__ == "__main__":
    main()
