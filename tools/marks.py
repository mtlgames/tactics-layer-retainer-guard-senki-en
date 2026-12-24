"""marks.py: the emotion marks beside a portrait (`@iN>`, gra/mes_efe/mes_efe_NN) keep off the text.

The game's own marks reach a few pixels into the first letter of a line. A kanji cell has an empty edge there, an English letter
does not. Every sprite of the dialogue box sits on the middle of the screen; where a mark appears is in its animation (NANR), so
moving it left is a change of data. A mark that does not touch the text stays where it was.

    python -X utf8 tools/marks.py        the marks that move, and how far

edits(fs) -> {file: bytes} is what tools/build.py puts in."""
import struct

import numpy as np

import gfx

MIDDLE = 128, 96
TEXT = 55, 125, 169  # first column that must stay free (the text starts at 56), rows of the three lines, lower screen: as in
# debug/glyphs.py, AREA


def frames(d):
    """(offset of the frame's x in the file, cell, x, y, scale x, scale y) of an animation file."""
    o = struct.unpack_from("<H", d, 12)[0]
    if d[o:o + 4] != b"KNBA":
        raise ValueError("no animation block")
    b = o + 8
    sequences, _, seqs, table, data = struct.unpack_from("<HHIII", d, b)
    for i in range(sequences):
        n, _, kind, _, first = struct.unpack_from("<HHIII", d, b + seqs + i * 16)
        for k in range(n):
            at = b + data + struct.unpack_from("<I", d, b + table + (first // 8 + k) * 8)[0]
            if kind & 0xFFFF == 1:
                cell, _, sx, sy, x, y = struct.unpack_from("<HHiihh", d, at)
                yield at + 12, cell, x, y, sx / 4096, sy / 4096
            elif kind & 0xFFFF == 2:
                cell, _, x, y = struct.unpack_from("<HHhh", d, at)
                yield at + 4, cell, x, y, 1, 1
            else:
                raise ValueError("an animation without places")


def reach(bank, d):
    """The last column any frame of the mark covers in the rows of the text, -1 for none."""
    out = -1
    for _, cell, x, y, sx, sy in frames(d):
        if not bank.cells[cell]:
            continue
        pic, x0, y0 = bank.picture(bank.cells[cell])
        ys, xs = np.nonzero(pic)
        top = MIDDLE[1] + y + (ys + y0) * sy  # an enlarged pixel goes on to the right and down
        xs = xs[(top + sy > TEXT[1]) & (top < TEXT[2])]
        if len(xs):
            out = max(out, int(np.ceil(MIDDLE[0] + x + (int(xs.max()) + 1 + x0) * sx)) - 1)
    return out


def moves(fs):
    """{animation file: pixels to the left}"""
    out = {}
    for name in sorted(fs):
        if not (name.startswith("gra/mes_efe/") and name.lower().endswith(".nanr")):
            continue
        pic, cells = gfx.names_of(fs, name[4:-5])
        over = reach(gfx.Bank(fs[pic], fs[cells]), fs[name]) - TEXT[0] + 1
        if over > 0:
            out[name] = over
    return out


def edits(fs):
    out = {}
    for name, left in moves(fs).items():
        d = bytearray(fs[name])
        for at in sorted({f[0] for f in frames(fs[name])}):  # frames may share their data
            struct.pack_into("<h", d, at, struct.unpack_from("<h", d, at)[0] - left)
        out[name] = bytes(d)
    return out


def main():
    import ndspy.rom

    import unpack
    for name, left in moves(unpack.files(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))).items():
        print(f"{name}: {left} px left")


if __name__ == "__main__":
    main()
