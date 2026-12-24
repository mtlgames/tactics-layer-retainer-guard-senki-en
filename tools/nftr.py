"""nftr.py: read, change and write Nintendo's NFTR fonts, and make the game's two fonts proportional.

    python -X utf8 tools/nftr.py OUT.png     sheet of the English glyphs of both fonts, with their widths

english(data, size) gives Font12 or Font10 back with every ASCII glyph moved to the left edge of its cell and an advance of
its ink plus one pixel. Digits keep one width, so columns of numbers stay straight. The glyphs of fonts/latin.txt replace
or add to the game's own (it has no # $ & ^ { | } ~ or backtick, and squeezes M and W into 5 pixels).
Font(data).save() without a change gives the original bytes (tests/test_engine.py)."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "fonts" / "latin.txt"
ASCII = range(0x20, 0x7F)
SPACE = {12: 4, 10: 3}
NONE = 0xFFFF


class Font:
    def __init__(self, d):
        self.head = d[:16]
        blocks, o = [], 16
        while o < len(d):
            tag, n = d[o:o + 4][::-1], struct.unpack_from("<I", d, o + 4)[0]
            blocks.append((tag, d[o + 8:o + n]))
            o += n
        by = {t: b for t, b in blocks}
        if [t for t, _ in blocks][:3] != [b"FINF", b"CGLP", b"CWDH"] or sum(t == b"CWDH" for t, _ in blocks) != 1:
            raise ValueError("unexpected block order")
        self.finf, g = by[b"FINF"], by[b"CGLP"]
        self.cell = g[:8]
        self.w, self.h, self.size, self.bpp = g[0], g[1], struct.unpack_from("<H", g, 2)[0], g[6]
        first, last = struct.unpack_from("<HH", by[b"CWDH"])
        if first or self.bpp != 1:
            raise ValueError("not a 1 bpp font with one width table")
        self.glyphs = [g[8 + i * self.size:8 + (i + 1) * self.size] for i in range(last + 1)]
        self.widths = [struct.unpack_from("bBb", by[b"CWDH"], 8 + i * 3) for i in range(last + 1)]
        self.maps = [bytearray(b) for t, b in blocks if t == b"CMAP"]

    def index(self, code):
        """(map, offset of the glyph number in it) of a code; None when no table covers it."""
        for m in self.maps:
            a, z, kind = struct.unpack_from("<HHH", m)
            if not a <= code <= z:
                continue
            if kind == 1:
                return m, 12 + (code - a) * 2
            if kind == 2:
                for i in range(struct.unpack_from("<H", m, 12)[0]):
                    if struct.unpack_from("<H", m, 14 + i * 4)[0] == code:
                        return m, 16 + i * 4
        return None

    def glyph(self, code):
        at = self.index(code)
        g = struct.unpack_from("<H", *at)[0] if at else NONE
        return None if g == NONE else g

    def rows(self, code):
        """The glyph as h strings of # and ., or None."""
        g = self.glyph(code)
        if g is None:
            return None
        bits = "".join(f"{b:08b}" for b in self.glyphs[g]).translate({48: ".", 49: "#"})
        return [bits[y * self.w:(y + 1) * self.w] for y in range(self.h)]

    def put(self, code, rows, width):
        """Set a glyph and its (left, ink, advance); a code without a glyph gets a new one."""
        if len(rows) != self.h or any(len(r) > self.w for r in rows):
            raise ValueError(f"{chr(code)!r}: want {self.h} rows of at most {self.w}")
        bits = "".join(r.ljust(self.w, ".") for r in rows).translate({46: "0", 35: "1"})
        raw = int(bits.ljust(self.size * 8, "0"), 2).to_bytes(self.size, "big")
        g = self.glyph(code)
        if g is None:
            m, o = self.index(code)
            g = len(self.glyphs)
            struct.pack_into("<H", m, o, g)
            self.glyphs.append(raw)
            self.widths.append(width)
        self.glyphs[g], self.widths[g] = raw, width

    def save(self):
        n = len(self.glyphs)
        cglp = self.cell + b"".join(self.glyphs)
        cwdh = struct.pack("<HHI", 0, n - 1, 0) + b"".join(struct.pack("bBb", *w) for w in self.widths)
        bodies = [b"FINF", b"CGLP", b"CWDH"] + [b"CMAP"] * len(self.maps)
        data = [bytearray(self.finf), bytearray(cglp), bytearray(cwdh)] + [bytearray(m) for m in self.maps]
        at, o = [], 16
        for b in data:
            b.extend(bytes(-len(b) % 4))
            at.append(o + 8)
            o += 8 + len(b)
        struct.pack_into("<3I", data[0], 8, at[1], at[2], at[3])
        for i, b in enumerate(data[3:]):
            struct.pack_into("<I", b, 8, at[i + 4] if i + 4 < len(at) else 0)
        out = b"".join(t[::-1] + struct.pack("<I", 8 + len(b)) + b for t, b in zip(bodies, data))
        return self.head[:8] + struct.pack("<I", 16 + len(out)) + self.head[12:] + out


def art(path):
    """{section: {character: rows}} of a glyph source: "[name]" starts a section, "= X" a glyph, then its rows."""
    out, sec, cur = {}, None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("["):
            sec = out.setdefault(line.strip("[] "), {})
        elif line.startswith("= "):
            cur = sec.setdefault(line[2], [])
        elif line and not line.startswith(";"):
            cur.append(line)
    return out


def trim(rows):
    """(rows without the empty columns left of the ink, ink width)."""
    ink = [x for r in rows for x, c in enumerate(r) if c == "#"]
    if not ink:
        return rows, 0
    return [r[min(ink):] for r in rows], max(ink) - min(ink) + 1


def thick(rows):
    """The rows of a letter with every stroke one pixel wider."""
    return ["".join("#" if "#" in (r + ".")[max(0, x - 1):x + 1] else "." for x in range(len(r) + 1)) for r in rows]


def english(data, size):
    f = Font(data)
    own = art(ART)[str(size)]
    digit = max(trim(f.rows(ord(c)))[1] for c in "0123456789") + 1
    for code in ASCII:
        rows = own.get(chr(code)) or f.rows(code)
        rows = [r.ljust(f.w, ".") for r in rows] + ["." * f.w] * (f.h - len(rows))
        rows, ink = trim(rows)
        left = 0
        if chr(code).isdigit():
            left, advance = (digit - 1 - ink) // 2, digit
        else:
            advance = ink + 1 if ink else SPACE[size]
        f.put(code, rows, (left, ink, advance))
    return f.save()


def advances(data):
    """256 bytes: how far each byte moves the pen. Lead bytes count for their whole full-width character, which the
    dialogue code adds itself."""
    f = Font(data)
    return bytes(f.widths[f.glyph(c)][2] if f.glyph(c) is not None else 0 for c in range(256))


def main():
    from PIL import Image, ImageDraw
    import ndspy.rom
    import unpack
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    fs = unpack.files(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))
    im = Image.new("RGB", (16 * 58, 2 * 6 * 64), "white")
    dr = ImageDraw.Draw(im)
    for k, size in enumerate((12, 10)):
        f = Font(english(fs[f"font/Font{size}.NFTR"], size))
        for c in ASCII:
            x, y = c % 16 * 58, (k * 6 + c // 16 - 2) * 64
            dr.text((x, y), f"{chr(c)} {f.widths[f.glyph(c)][2]}", fill="red")
            for j, row in enumerate(f.rows(c)):
                for i, v in enumerate(row):
                    if v == "#":
                        dr.rectangle([x + i * 4, y + 14 + j * 4, x + i * 4 + 3, y + 17 + j * 4], fill="black")
    im.save(sys.argv[1])


if __name__ == "__main__":
    main()
