"""gfx.py: English for the words the game draws as sprites. gfx/labels.tsv says what to write where; nothing of the original art is
stored in the repo, every picture is made from the player's own ROM at build time.

    python -X utf8 tools/gfx.py                 draw all: work/gfx/en/<file> (edited files) and work/gfx/en/<file>.png (old over new)
    python -X utf8 tools/gfx.py --only town     only files whose name holds this text
    python -X utf8 tools/gfx.py rows            which `todo` rows of docs/re/graphics.tsv neither a label nor a picture
                                                of gfx/art/ (tools/art.py) covers (exit 1 when any)

edits(fs) -> {file: bytes} is what tools/build.py puts in.

gfx/labels.tsv, tab-separated, `#` comments:
    file    under gra/, without extension (common/Common_Battle)
    cells   cells to change: 194,195 or 194-199
    tiles   the word's sprites in those cells, by tile number: 251+7 (seven units from 251), 251+7,300+2
    how     `new`: the word has sprites of its own. They are taken out and the English gets new ones, as wide as it needs, in the
            tiles all words of the file gave back. Or an area `x,y,w,h` of the sprites' own picture: the English is drawn over it.
            `button`: the face of one of the brown key buttons, wherever it is in the picture
    under   for an area, what covers the old word first: `0` transparent, `c12` column 12 of each row, `p12:5` five columns from 12
            repeated, `r4488` one colour a row, `-` nothing. `225=429+12/p50:5` takes the columns from other sprites
            (cell=tiles) of the original, `225=429+12/s` the same area of them
    style   see STYLES
    font    big, bold, small, tiny, or several (big/bold): the first that fits. sign, day: gfx/signs.txt. stamp: two lines on a
            square button (tools/stamp.py)
    align   l, c, r: which edge of the old word stays (new), or where in the area; with an offset: l+2, c-1. m16: the middle of
            the word is column 16 of the cell (new). ^1 behind it: one row higher than the middle of the old word (new)
    width   most pixels the word may take (new); - for an area
    text    the English; `|` starts a new line in an area; (none) takes the old word out and puts nothing in
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nftr
import nitro
import stamp

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "gfx" / "labels.tsv"
SIGNS = ROOT / "gfx" / "signs.txt"
TAILS = 3  # rows a letter like g may hang below an area
SURVEY = ROOT / "docs" / "re" / "graphics.tsv"
OUT = ROOT / "work" / "gfx" / "en"
SIZES = {(32, 16): (1, 2), (16, 16): (0, 1), (8, 16): (2, 0)}  # width, height -> shape, size of a sprite

# outline, shade (corners of the strokes), ink; ink as a list: from the top row of the capitals down. None: not drawn
STYLES = {
    "square": (None, 7, 14), "button": (10, 11, 7), "menu": (3, 8, 11), "skip": (15, 15, 8), "pipe": (None, 7, 4),
    "title": (8, 5, [2, 2, 1, 1, 1, 1, 1, 1, 2, 2, 2]), "class": (None, 9, 9), "stat": (9, 12, 15),
    "option": (1, 9, [14, 14, 10, 10, 12, 12, 12, 7, 7, 9]), "place": (None, 14, 14), "name": (15, 14, 12), "town": (8, 29, 27),
    "world": (13, 11, 9), "forget": (None, 6, 11), "bubble": (2, 10, 5), "panel": (3, 8, 14), "icon": (None, 5, 5),
    "price": (None, 9, 9), "day": (None, 3, 3),
}

# menu boxes too narrow for the English: {cell to make: cell it is made from}, pixels, tiles of the ends, tiles of the middle.
# The box beside the keyboard has the cells 195-198 too, and no room: the wide one takes the unused 199-202, which
# engine.OV2_SITES makes the party screen show. 207-227 are its bars, those from 228 on the keyboard's
WIDER = {"common/Common_Hensei": ({**{c + 4: c for c in range(195, 199)}, **{c: c for c in range(207, 228)}},
                                  16, {192, 212}, {194, 198, 206})}


class Font:
    """glyphs: {character: rows of 0 none, 1 outline, 2 shade, 3 ink}; neighbours share their outline."""

    def __init__(self, glyphs, space):
        self.glyphs, self.space = glyphs, space
        ys = [y for y, r in enumerate(glyphs.get("H") or next(iter(glyphs.values()))) if any(v > 1 for v in r)]
        self.top, self.caps = ys[0], ys[-1] - ys[0] + 1

    def draw(self, text):
        """The text as an array, and the row its capitals start on."""
        bad = set(text) - set(self.glyphs) - {" "}
        if bad:
            raise ValueError(f"no glyph for {''.join(sorted(bad))!r}: {text}")
        w = sum(self.space if c == " " else len(self.glyphs[c][0]) - 1 for c in text) + 1
        h = max(len(g) for g in self.glyphs.values())
        out, x = np.zeros((h, w), np.uint8), 0
        for c in text:
            if c == " ":
                x += self.space
                continue
            g = np.array(self.glyphs[c], np.uint8)
            part = out[:len(g), x:x + g.shape[1]]
            np.maximum(part, g, out=part)
            x += g.shape[1] - 1
        return out, self.top


def fonts(fs):
    import engine
    big = engine.plate_letters(fs)[0]
    out = {"big": Font(big, 5)}
    for name, file, size, heavy in (("bold", "font/Font12.NFTR", 12, True), ("small", "font/Font12.NFTR", 12, False),
                                    ("tiny", "font/Font10.NFTR", 10, False)):
        font = nftr.Font(nftr.english(fs[file], size))
        glyphs = {}
        for c in range(0x21, 0x7F):
            rows = ["."] + font.rows(c) + ["."]
            if heavy:
                rows = nftr.thick(rows)
            w = max(map(len, rows))
            ink = {(x + 1, y) for y, r in enumerate(rows) for x, v in enumerate(r) if v == "#"}
            near = {(x + i, y + j) for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1)}
            g = [[3 if (x, y) in ink else 1 if (x, y) in near else 0 for x in range(w + 2)] for y in range(len(rows))]
            used = [x for x in range(w + 2) if any(r[x] for r in g)]
            if used:
                glyphs[chr(c)] = [r[used[0]:used[-1] + 1] for r in g]
        out[name] = Font(glyphs, 3)
    for name, glyphs in nftr.art(SIGNS).items():
        out[name] = Font({c: [[3 if v == "#" else 0 for v in r] + [0] * 2 for r in rows] for c, rows in glyphs.items()}, 3)
    return out


def paint(font, text, style):
    """The text in palette numbers (0 is transparent), the row its capitals start on, and their height."""
    px, top = font.draw(text)
    outline, shade, ink = STYLES[style]
    inks = ink if isinstance(ink, list) else [ink]
    out = np.zeros_like(px)
    if outline:
        out[px == 1] = outline
    out[px == 2] = shade
    for y in range(len(px)):
        out[y][px[y] == 3] = inks[min(max(y - top, 0) * len(inks) // font.caps, len(inks) - 1)]
    used = np.nonzero(out.any(0))[0]
    return out[:, used[0]:used[-1] + 1], top, font.caps


def pick(all_fonts, names, text, width, style):
    """The first font of `names` (big/bold) in which every line fits `width` pixels."""
    widths = {}
    for n in names.split("/"):
        widths[n] = max(paint(all_fonts[n], t, style)[0].shape[1] for t in text.split("|"))
        if widths[n] <= width:
            return all_fonts[n]
    raise ValueError(f"{text!r} does not fit {width} px: {widths}")


class Bank:
    """One picture file (NCGR or NCBR) with its cells (NCER)."""

    def __init__(self, char, cell):
        self.head, self.cell_file = char, cell
        self.ch = nitro.Chars(char)
        self.px = np.array(self.ch.px)
        self.jp = self.px.copy()
        b = nitro.blocks(cell)[b"KBEC"]
        n, self.ext, off, self.mode, transfer = struct.unpack_from("<HHIII", b)
        if self.ext & 1 or transfer:
            raise ValueError("cells with bounds or transfer data: draw into areas only")
        self.unit = (32 << self.mode) * 8 // self.ch.bpp  # pixels in one tile number
        self.attr, self.cells = [], []
        for i in range(n):
            count, attr, o = struct.unpack_from("<HHI", b, off + i * 8)
            self.attr.append(attr)
            self.cells.append([list(struct.unpack_from("<HHH", b, off + n * 8 + o + k * 6)) for k in range(count)])
        self.block = bytes(b[:off])
        self.free = set()
        self.changed = set()

    @staticmethod
    def place(o):
        """x, y, width, height, tile of a sprite."""
        w, h = nitro.OBJ[o[0] >> 14][o[1] >> 14]
        x, y = o[1] & 511, o[0] & 255
        return x - 512 if x > 255 else x, y - 256 if y > 127 else y, w, h, o[2] & 1023

    def units(self, o):
        _, _, w, h, _ = self.place(o)
        return max(1, -(-w * h // self.unit))

    def _shape(self, w, h, back=False):
        """Reorder of w x h pixels between the picture and the file (8x8 tiles unless the file is linear)."""
        if self.ch.linear:
            return lambda a: a.reshape(-1) if back else a.reshape(h, w)
        if back:
            return lambda a: a.reshape(h // 8, 8, w // 8, 8).swapaxes(1, 2).reshape(-1)
        return lambda a: a.reshape(h // 8, w // 8, 8, 8).swapaxes(1, 2).reshape(h, w)

    def get(self, o, jp=False):
        _, _, w, h, t = self.place(o)
        return self._shape(w, h)((self.jp if jp else self.px)[t * self.unit:t * self.unit + w * h])

    def put(self, o, a):
        _, _, w, h, t = self.place(o)
        self.px[t * self.unit:t * self.unit + w * h] = self._shape(w, h, True)(np.ascontiguousarray(a))
        self.changed |= set(range(t, t + self.units(o)))

    def find(self, cell, tiles):
        objs = [o for o in self.cells[cell] if self.place(o)[4] in tiles]
        if not objs:
            raise ValueError(f"cell {cell} has no sprite with these tiles")
        return objs

    def picture(self, objs, jp=False):
        """The sprites drawn together (jp: as in the original), and the place of the top left corner."""
        at = [self.place(o) for o in objs]
        x0, y0 = min(a[0] for a in at), min(a[1] for a in at)
        out = np.zeros((max(a[1] + a[3] for a in at) - y0, max(a[0] + a[2] for a in at) - x0), np.uint8)
        for o, (x, y, w, h, _) in reversed(list(zip(objs, at))):
            a = self.get(o, jp)
            part = out[y - y0:y - y0 + h, x - x0:x - x0 + w]
            part[a > 0] = a[a > 0]
        return out, x0, y0

    @staticmethod
    def where(text):
        """(cell, tiles) of "225=429+12"."""
        cell, _, tiles = text.partition("=")
        return (int(cell), tile_set(tiles)) if text else None

    def draw_area(self, cells, tiles, area, under, image_of):
        """Draws over an area of the picture that the sprites make together in the first cell."""
        objs = self.find(cells[0], tiles)
        pic, x0, y0 = self.picture(objs)
        if area == "button":
            ys, xs = np.nonzero(pic)
            area = xs.min() + 4, ys.min() + 4, 47, 12
        x, y, w, h = area
        if x + w > pic.shape[1] or y + h > pic.shape[0]:
            raise ValueError(f"area {area} is outside the {pic.shape[1]}x{pic.shape[0]} picture")
        source, _, how = under.rpartition("/")
        clean = self.picture(self.find(*source), True)[0] if (source := self.where(source)) else pic.copy()
        if how == "0":
            pic[y:y + h, x:x + w] = 0
        elif how == "s":
            pic[y:y + h, x:x + w] = clean[y:y + h, x:x + w]
        elif how[0] == "r":
            pic[y:y + h, x:x + w] = np.array([int(v, 16) for v in how[1:]], np.uint8)[:, None]
        elif how[0] in "cp":
            first, _, period = how[1:].partition(":")
            for k in range(w):
                pic[y:y + h, x + k] = clean[y:y + h, int(first) + k % int(period or 1)]
        a, ax = image_of(w, h)  # the tail of a letter may leave the area at the bottom, but not the picture
        over = pic[y:y + h + TAILS, x + ax:x + ax + a.shape[1]]
        if ax < 0 or ax + a.shape[1] > w or a[len(over):].any():
            raise ValueError(f"the text takes {a.shape[1]} px and {len(a)} rows, the area is {w}x{h}")
        a = a[:len(over)]
        over = over[:len(a)]
        over[a > 0] = a[a > 0]
        seen = set()
        for o in objs:
            ox, oy, ow, oh, t = self.place(o)
            if t in seen:
                continue
            seen.add(t)
            self.put(o, pic[oy - y0:oy - y0 + oh, ox - x0:ox - x0 + ow])

    def widen(self, cells, n, ends, middle):
        """Menu boxes and their bars n pixels wider to the left: the left ends move, the first middle piece gets a copy."""
        for c, source in cells.items():
            objs, out = self.cells[source], []
            first = {t: min(self.place(o)[0] for o in objs if self.place(o)[4] == t) for t in {self.place(o)[4] for o in objs}}
            for o in objs:
                x, _, _, _, t = self.place(o)
                moved = [o[0], o[1] & ~511 | x - n & 511, o[2]]
                if x == first[t] and t in ends:
                    o = moved
                if x == first[t] and t in middle:
                    out.append(moved)  # in front: it covers the old left border
                out.append(o)
            self.cells[c] = out

    def release(self, cells, tiles):
        """Takes the word's sprites out of the cells. {cell: (ids of the sprites behind it, its attributes, ink box)}."""
        out = {}
        for c in cells:
            objs = self.find(c, tiles)
            pic, x0, y0 = self.picture(objs)
            ys, xs = np.nonzero(pic)
            at = next(i for i, o in enumerate(self.cells[c]) if o in objs)
            behind = {id(o) for o in self.cells[c][at:] if o not in objs}
            out[c] = behind, list(objs[0]), tuple(int(v) for v in (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1))
            for o in objs:
                t = self.place(o)[4]
                self.free |= set(range(t, t + self.units(o)))
        for c in cells:
            self.cells[c] = [o for o in self.cells[c] if self.place(o)[4] not in tiles]
        used = {t for c in self.cells for o in c for t in range(self.place(o)[4], self.place(o)[4] + self.units(o))}
        self.free -= used
        return out

    def take(self, n):
        """n free tile numbers in a row; the file grows when there are none."""
        run = []
        for t in sorted(self.free):
            run = run + [t] if run and t == run[-1] + 1 else [t]
            if len(run) == n:
                break
        else:
            end = len(self.px) // self.unit
            self.px = np.concatenate([self.px[:end * self.unit], np.zeros(n * self.unit, np.uint8)])
            run = list(range(end, end + n))
            if run[-1] > 1023:
                raise ValueError("no tile numbers left")
        self.free -= set(run)
        return run[0]

    def new_word(self, places, image, top, caps, align, shift, lift=0):
        """Sprites for the image, in the cells of `places` (from release)."""
        rows = [y for y in range(len(image)) if image[y].any()]
        first = max(0, min(rows[0], rows[-1] - 15))
        image = image[first:rows[-1] + 1]
        h, w = image.shape
        if h > 16:
            raise ValueError(f"{h} rows high, a word has 16")
        parts, x = [], 0
        full = np.zeros((16, w + 32), np.uint8)
        full[:h, :w] = image
        while x < w:
            size = next(s for s in ((32, 16), (16, 16), (8, 16)) if s[0] <= max(8, -(-(w - x) // 8) * 8))
            shape, big = SIZES[size]
            o = [shape << 14, big << 14, self.take(max(1, -(-size[0] * 16 // self.unit)))]
            self.put(o, full[:, x:x + size[0]])
            parts.append((x, o))
            x += size[0]
        for c, (behind, like, (x0, y0, x1, y1)) in places.items():
            at = next((i for i, o in enumerate(self.cells[c]) if id(o) in behind), len(self.cells[c]))
            left = {"l": x0, "c": (x0 + x1 - w) // 2, "r": x1 - w, "m": -(w // 2)}[align] + shift
            up = (y0 + y1 - caps) // 2 - (top - first) - lift
            objs = []
            for x, o in parts:
                objs.append([o[0] | like[0] & 0x2C00 | up & 255, o[1] | left + x & 511, o[2] | like[2] & 0xFC00])
            self.cells[c][at:at] = objs

    def files(self):
        """The two files."""
        px = self.px
        raw = bytes((px[::2] | px[1::2] << 4).astype(np.uint8)) if self.ch.bpp == 4 else px.astype(np.uint8).tobytes()
        return resized(self.head, b"RAHC", raw), self.cell_bytes()

    def cell_bytes(self):
        table, data = b"", b""
        for attr, objs in zip(self.attr, self.cells):
            table += struct.pack("<HHI", len(objs), attr, len(data))
            data += b"".join(struct.pack("<3H", *o) for o in objs)
        body = self.block + table + data
        body += bytes(-len(body) % 4)
        d = self.cell_file
        o = struct.unpack_from("<H", d, 12)[0]
        if d[o:o + 4] != b"KBEC":
            raise ValueError("the cells are not the first block")
        size = struct.unpack_from("<I", d, o + 4)[0]
        out = bytearray(d[:o + 4] + struct.pack("<I", len(body) + 8) + body + d[o + size:])
        struct.pack_into("<I", out, 8, len(out))
        return bytes(out)


def resized(d, tag, raw):
    """A picture file with other pixels."""
    o = struct.unpack_from("<H", d, 12)[0]
    if d[o:o + 4] != tag:
        raise ValueError("the pixels are not the first block")
    size = struct.unpack_from("<I", d, o + 4)[0]
    old, off = struct.unpack_from("<II", d, o + 8 + 16)
    at = o + 8 + off
    out = bytearray(d[:at] + raw + d[at + old:])
    struct.pack_into("<I", out, o + 8 + 16, len(raw))
    struct.pack_into("<I", out, o + 4, size + len(raw) - old)
    struct.pack_into("<I", out, 8, len(out))
    return bytes(out)


def numbers(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def tile_set(text):
    out = set()
    for part in text.split(","):
        a, _, n = part.partition("+")
        out |= set(range(int(a), int(a) + int(n or 1)))
    return out


def labels(path=LABELS):
    """[dict] of gfx/labels.tsv."""
    names = ("file", "cells", "tiles", "how", "under", "style", "font", "align", "width", "text")
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        f = line.split("\t")
        if len(f) != len(names):
            raise ValueError(f"{path.name}:{n}: {len(f)} columns, wants {len(names)}")
        out.append(dict(zip(names, f), line=n))
    return out


def names_of(fs, name):
    """(picture file, cell file) of a label's file name."""
    lower = {n.lower(): n for n in fs}
    pic = next(lower[k] for e in ("ncgr", "ncbr") if (k := f"gra/{name}.{e}".lower()) in lower)
    return pic, lower[f"gra/{name}.ncer".lower()]


def edits(fs, only=None):
    """{file: bytes} for the build. fs: {name: contents, unpacked}."""
    out, by_file, all_fonts, bad = {}, {}, fonts(fs), []
    for r in labels():
        if not only or only in r["file"]:
            by_file.setdefault(r["file"], []).append(r)
    for name, rows in by_file.items():
        pic, cer = names_of(fs, name)
        bank = Bank(fs[pic], fs[cer])
        if name in WIDER:
            bank.widen(*WIDER[name])
        for r in rows:  # first take out every old word, so the new ones find room
            try:
                r["places"] = bank.release(numbers(r["cells"]), tile_set(r["tiles"])) if r["how"] == "new" else None
            except ValueError as e:
                bad.append(f"{LABELS.name}:{r['line']} ({name}): {e}")
        for r in sorted(rows, key=lambda r: -len(r["text"])):
            try:
                draw(bank, r, all_fonts)
            except ValueError as e:
                bad.append(f"{LABELS.name}:{r['line']} ({name}): {e}")
        out[pic], out[cer] = bank.files()
    if bad:
        raise ValueError("\n" + "\n".join(bad))
    return out


def draw(bank, r, all_fonts):
    m = re.fullmatch(r"(?:([lcr])([+-]\d+)?|(m)(\d+))(?:\^(-?\d+))?", r["align"])
    align, shift, lift = m[1] or m[3], int(m[2] or m[4] or 0), int(m[5] or 0)
    nothing = r["text"] == "(none)"
    if r["how"] == "new":
        if nothing:
            return
        font = pick(all_fonts, r["font"], r["text"], int(r["width"]), r["style"])
        bank.new_word(r["places"], *paint(font, r["text"], r["style"]), align, shift, lift)
        return
    area = r["how"] if r["how"] == "button" else tuple(int(v) for v in r["how"].split(","))

    def image_of(w, h):
        if nothing:
            return np.zeros((1, 1), np.uint8), 0
        if r["font"] == "stamp":
            x, y = area[:2]
            return (stamp.draw(all_fonts["small"], r["text"])[y:y + h, x:x + w] * STYLES[r["style"]][2]).astype(np.uint8), 0
        font = pick(all_fonts, r["font"], r["text"], w, r["style"])
        lines = [paint(font, t, r["style"]) for t in r["text"].split("|")]
        step = font.caps + 4
        height = step * (len(lines) - 1) + font.caps
        width = max(a.shape[1] for a, _, _ in lines)
        image = np.zeros((h + 32, width), np.uint8)
        for k, (a, top, _) in enumerate(lines):
            x = {"l": 0, "c": (width - a.shape[1]) // 2, "r": width - a.shape[1]}[align]
            y = 16 + (h - height + 1) // 2 + k * step - top
            part = image[y:y + a.shape[0], x:x + a.shape[1]]
            np.maximum(part, a, out=part)
        if image[:16].any():
            raise ValueError(f"{len(lines)} lines are too high for {h} rows")
        rows = np.nonzero(image.any(1))[0]
        return image[16:rows[-1] + 1], {"l": 0, "c": (w - width) // 2, "r": w - width}[align] + shift

    bank.draw_area(numbers(r["cells"]), tile_set(r["tiles"]), area, r["under"], image_of)


def compare(fs, new, name, path):
    """Every changed cell, the original over the English, as a picture."""
    from PIL import Image, ImageDraw
    pic, cer = names_of(fs, name)
    pal = nitro.palette(fs[next(n for n in fs if n.lower() == f"gra/{name}.nclr".lower())])
    sides = []
    for d in (fs, new):
        cells, mode, at = nitro.cells(d[cer])
        ch = nitro.Chars(d[pic])
        sides.append([nitro.draw_cell(c, mode, ch, pal, at[i]) for i, c in enumerate(cells)])
    rows = [(i, a, b) for i, (a, b) in enumerate(zip(*sides)) if a and b and (a.size != b.size or a.tobytes() != b.tobytes())]
    x = y = high = 0
    placed = []
    for i, a, b in rows:
        w, h = max(a.width, b.width, 20) * 2 + 8, (a.height + b.height) * 2 + 18
        if x + w > 1100:
            x, y, high = 0, y + high, 0
        placed.append((x, y, i, a, b))
        x, high = x + w, max(high, h)
    sheet = Image.new("RGB", (1100, max(1, y + high)), nitro.BACK)
    for x, y, i, a, b in placed:
        ImageDraw.Draw(sheet).text((x, y), str(i), fill=(255, 255, 0))
        for im, dy in ((a, 11), (b, 13 + a.height * 2)):
            sheet.paste(im.resize((im.width * 2, im.height * 2), 0), (x, y + dy))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path)
    return len(rows)


def survey():
    """[(file, cells, japanese)] of the rows of docs/re/graphics.tsv still to do."""
    rows = [line.split("\t") for line in SURVEY.read_text(encoding="utf-8").splitlines()[1:]]
    return [(r[1], [] if r[2] == "-" else numbers(r[2]), r[4]) for r in rows if r[0] == "todo"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", default="draw", choices=["draw", "rows"])
    ap.add_argument("--only")
    a = ap.parse_args()
    if a.cmd == "rows":
        done = {}
        for r in labels():
            done.setdefault(r["file"], set()).update(numbers(r["cells"]))
        import art
        drawn = {re.sub(r"_\d+(-\d+)?$", "", n) if "@" in n else n for n in art.names()}  # by the first cell that shows it
        left = [(f, c, jp) for f, c, jp in survey()
                if (f"{f}@{c[0]}" if c else f) not in drawn and (not c or set(c) - done.get(f, set()))]
        for f, c, jp in left:
            print(f, ",".join(map(str, c)) or "-", jp, sep="\t")
        print(f"{len(left)} rows left")
        return int(bool(left))
    import ndspy.rom

    import build
    import unpack
    fs = unpack.files(ndspy.rom.NintendoDSRom(build.ROM.read_bytes()))
    new = edits(fs, a.only)
    for name in dict.fromkeys(r["file"] for r in labels() if not a.only or a.only in r["file"]):
        n = compare(fs, new, name, OUT / f"{name}.png")
        pic, _ = names_of(fs, name)
        print(f"{name}: {n} cells changed, {len(new[pic]) - len(fs[pic]):+d} bytes of pixels")
    for n, d in new.items():
        (OUT / n).parent.mkdir(parents=True, exist_ok=True)
        (OUT / n).write_bytes(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
