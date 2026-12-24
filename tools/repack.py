"""repack.py: put edited files and code back into the ROM image. With no edits the image comes out byte-identical.

repack(orig, files={"data/x.dat": bytes}, code={"arm9": bytes, "ov1": bytes}) -> image
    files: contents as the game uses them; a file stored as LZ11 is compressed again here
    code:  the whole module, decompressed ("arm9", "ov0", "ov1", "ov2")
    banner: the icon and titles block, checksum included

Files may change size: every later file moves and the file table follows. Growing a code module into the RAM after it is
not handled: ARM9 and the overlays must keep their length (new code goes to the hook space in docs/re/layout.md)."""
import struct

import ndspy.codeCompression
import ndspy.rom

import blz
import lz11
import ndsrom
import nitro

ARM9_END = 0xB64 + 0x14  # module parameters: RAM address where the compressed ARM9 ends
OVERLAY = 32  # bytes per overlay table entry; word 7 = compressed size, bit 24 = compressed


def unpacked(d):
    """A stored file as the game uses it."""
    return nitro.lz11(d) if d[:1] == b"\x11" else bytes(d)


def get_file(rom, name):
    return unpacked(rom.files[file_id(rom, name)])


def file_id(rom, name):
    i = rom.filenames.idOf(name)
    if i is None:
        raise KeyError(f"no file {name} in the ROM")
    return i


def is_lz(name, stored):
    """Compressed in the ROM? The name alone does not tell: 90 `_LZ.NCLR` files are stored plain."""
    return name.rsplit(".", 1)[0].endswith("_LZ") and stored[:1] == b"\x11"


def stored_code(rom, name):
    return bytes(rom.arm9 if name == "arm9" else rom.files[int(name[2:])])


def get_code(rom, name):
    return bytes(ndspy.codeCompression.decompress(stored_code(rom, name)))


def set_code(rom, name, d):
    old = blz.unpacked_len(stored_code(rom, name))
    if len(d) != old and (name != "arm9" or len(d) < old):
        raise ValueError(f"{name}: {len(d)} bytes, must stay {old}")
    if name == "arm9":  # may grow by an autoload block (tools/engine.py), which moves its own parameters
        a = bytearray(blz.compress(d, blz.ARM9_PLAIN))
        struct.pack_into("<I", a, ARM9_END, rom.arm9RamAddress + len(a))
        rom.arm9 = bytes(a)
        return
    n = int(name[2:])
    stored = blz.compress(d)
    table = bytearray(rom.arm9OverlayTable)
    struct.pack_into("<I", table, n * OVERLAY + 28, len(stored) | 1 << 24)
    rom.arm9OverlayTable = bytes(table)
    rom.files[n] = stored


def repack(orig, files=None, code=None, banner=None):
    rom = ndspy.rom.NintendoDSRom(orig)
    if banner:
        rom.iconBanner = banner
    for name, d in (files or {}).items():
        i = file_id(rom, name)
        rom.files[i] = lz11.compress(d) if is_lz(name, rom.files[i]) else bytes(d)
    for name, d in (code or {}).items():
        set_code(rom, name, d)
    out = ndsrom.save(rom, orig)
    if len(out) != len(orig):
        raise ValueError(f"image is {len(out)} bytes, the cartridge holds {len(orig)}")
    return out
