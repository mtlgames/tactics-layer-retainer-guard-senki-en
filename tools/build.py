"""build.py [OUT.nds]: rom/<dump> -> build/tactics-layer_en.nds. Refuses any dump not listed in rom.sha1.
OUT.nds: write there instead, to try something while a long run uses the build.

Puts the English of script/ into the image (tools/script.py), the code changes (tools/engine.py), the proportional fonts
(tools/nftr.py) and the English pictures (tools/gfx.py, tools/art.py). A string without English stays as it was."""
import sys
from pathlib import Path

import ndspy.rom

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art
import check_rom
import engine
import gfx
import marks
import nftr
import repack
import script
import unpack

FONTS = {"font/Font12.NFTR": 12, "font/Font10.NFTR": 10}
ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds"
OUT = ROOT / "build" / "tactics-layer_en.nds"


def build(orig, english=None, with_engine=True):
    """The patched image for the original image `orig`. english: {id: text}, by default what script/ holds.
    with_engine=False leaves the game's code and fonts alone (then only text that fits its place goes in)."""
    rom = ndspy.rom.NintendoDSRom(orig)
    pool = engine.Pool() if with_engine else None
    new = script.edits(rom, script.english() if english is None else english, pool)
    banner = new.pop("banner", None)
    code = {n: new.pop(n) for n in script.CODE_BASE if n in new}
    if with_engine:
        fs = unpack.files(rom)
        code["arm9"] = engine.install(code.get("arm9") or repack.get_code(rom, "arm9"), fs, pool)
        code["ov2"] = bytes(engine.patched(code.get("ov2") or repack.get_code(rom, "ov2"), engine.OV2, engine.OV2_SITES))
        new |= {n: nftr.english(fs[n], size) for n, size in FONTS.items()}
        new = art.edits(fs, new | marks.edits(fs) | gfx.edits(fs))
    return repack.repack(orig, files=new, code=code, banner=banner)


def main():
    check_rom.check()
    to = Path(sys.argv[1]).resolve() if sys.argv[1:] else OUT
    out = build(ROM.read_bytes())
    to.parent.mkdir(exist_ok=True)
    to.write_bytes(out)
    print(f"built {to.relative_to(ROOT).as_posix() if to.is_relative_to(ROOT) else to} ({len(out)} bytes)")


if __name__ == "__main__":
    main()
