"""moved.py OUT.nds: the original game with every named file at another ROM address (the first one grown by 5,000 bytes).

Proves that the game finds files by name or number, never by address: run scenes on it (scene_states.py regen --rom)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
import ndspy.rom
import repack


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    orig = build.ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    named = [i for i in rom.sortedFileIds if rom.filenames.filenameOf(i)]
    first = rom.filenames.filenameOf(named[0])
    out = repack.repack(orig, {first: repack.get_file(rom, first) + bytes(5000)})
    Path(sys.argv[1]).write_bytes(out)
    print(f"{sys.argv[1]}: {first} grown, {len(named) - 1} files moved")


if __name__ == "__main__":
    main()
