"""build.py: rom/<dump> -> build/tactics-layer_en.nds. Refuses any dump not listed in rom.sha1.

Puts the English of script/ into the image (tools/script.py); a string without English stays as it was."""
import sys
from pathlib import Path

import ndspy.rom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_rom
import repack
import script

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds"
OUT = ROOT / "build" / "tactics-layer_en.nds"


def build(orig, english=None):
    """The patched image for the original image `orig`. english: {id: text}, by default what script/ holds."""
    new = script.edits(ndspy.rom.NintendoDSRom(orig), script.english() if english is None else english)
    banner = new.pop("banner", None)
    code = {n: new.pop(n) for n in script.CODE_BASE if n in new}
    return repack.repack(orig, files=new, code=code, banner=banner)


def main():
    check_rom.check()
    out = build(ROM.read_bytes())
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(out)
    print(f"built {OUT.relative_to(ROOT).as_posix()} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
