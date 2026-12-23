"""build.py: rom/<dump> -> build/tactics-layer_en.nds. Refuses any dump not listed in rom.sha1.

No edits are inserted yet: the image is unpacked and repacked, and comes out identical. Later phases pass their edited
files and code to repack() in build()."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rom
import repack

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds"
OUT = ROOT / "build" / "tactics-layer_en.nds"


def build(orig):
    """The patched image for the original image `orig` (bytes in, bytes out)."""
    return repack.repack(orig)


def main():
    check_rom.check()
    out = build(ROM.read_bytes())
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(out)
    print(f"built {OUT.relative_to(ROOT).as_posix()} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
