"""art.py: hand-made English pictures, for lettering that is part of a drawing (contest logos, place cards, calendar).

    python -X utf8 tools/art.py export NAME ..      the original as work/gfx/art/jp/<NAME>.png and, unless it is there, a copy to
                                                    draw on, work/gfx/art/en/<NAME>.png (RGBA, 1:1)
    python -X utf8 tools/art.py import NAME ..      work/gfx/art/en/<NAME>.png -> gfx/art/<NAME>.png, only the changed pixels
    python -X utf8 tools/art.py show NAME ..        work/gfx/art/<NAME>.png: original, English as the game will show it (3x)

NAME: a file under gra/ without extension, with @cell when it is drawn by cells: contest/ContestBoard001@1, bgimg/place/Place00_LZ.
@15_4-6: only sprites 4 to 6 of cell 15 (a word that other sprites partly cover). A `*` in the name stands for anything.
Most pictures here are drawn by tools/letter.py.

gfx/art/ holds only what we drew: a pixel with alpha 0 is as in the original, alpha 1 is taken out (transparent), alpha 255 has our
colour. The picture keeps its own palette: each colour becomes the nearest one there. edits(fs, new) is what tools/build.py calls."""
import argparse
import fnmatch
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nitro
from gfx import resized

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "gfx" / "art"
WORK = ROOT / "work" / "gfx" / "art"


def content(d):
    return nitro.lz11(d) if d[:1] == b"\x11" else bytes(d)


def place_palette(n):
    """The three kinds of place cards: our world, the other world, the castle."""
    return f"PlaceC{1 if n < 30 else 2 if n < 45 else 3}"


class Picture:
    def __init__(self, fs, name, new=None):
        """new: files already edited, used instead of the original's."""
        stem, _, cell = name.partition("@")
        lower = {n.lower(): n for n in fs}
        get = lambda s, *ends: next((lower[k] for e in ends if (k := f"gra/{s}.{e}".lower()) in lower), None)
        read = lambda n: content((new or {}).get(n) or fs[n])
        self.file = get(stem, "ncgr", "ncbr")
        if not self.file:
            raise ValueError(f"no picture file {stem}")
        shared = re.sub(r"\d{3}$", "000", stem)
        place = re.fullmatch(r"(.*/)Place(\d\d)_LZ", stem)
        pal = get(place[1] + place_palette(int(place[2])) if place else stem, "nclr")
        self.pal = nitro.palette(read(pal)).astype(np.int32)
        self.data = read(self.file)
        self.ch = nitro.Chars(self.data)
        self.px = np.array(self.ch.px)
        parts = []  # (x, y, positions in the file, first colour), front to back
        if cell:
            cells, mode, at = nitro.cells(read(get(stem, "ncer") or get(shared, "ncer")))
            cell, _, some = cell.partition("_")
            first, _, last = some.partition("-")
            for x, y, w, h, tile, p, hf, vf, _ in cells[int(cell)][int(first or 0):int(last or first) + 1 if some else None]:
                start = ((tile << mode) * 32 + at[int(cell)]) * 8 // self.ch.bpp
                parts.append((x, y, self.shape(np.arange(start, start + w * h), w, h, hf, vf), p * 16 * (self.ch.bpp == 4)))
        elif m := get(stem, "nscr"):
            b = nitro.blocks(read(m))[b"NRCS"]
            w, h = struct.unpack_from("<HH", b)
            for i, e in enumerate(np.frombuffer(b[12:12 + w * h // 32], "<u2").astype(np.int32)):
                k = (e & 1023) * 64
                if k < len(self.px):
                    parts.append((i % (w // 8) * 8, i // (w // 8) * 8, self.shape(np.arange(k, k + 64), 8, 8, e >> 10 & 1, e >> 11 & 1),
                                  (e >> 12) * 16 * (self.ch.bpp == 4)))
        else:
            parts.append((0, 0, self.shape(np.arange(len(self.px)), self.ch.w * 8, self.ch.h * 8, 0, 0), 0))
        x0, y0 = min(p[0] for p in parts), min(p[1] for p in parts)
        self.parts = [(x - x0, y - y0, at, c) for x, y, at, c in parts]
        self.size = max(y + at.shape[0] for _, y, at, _ in self.parts), max(x + at.shape[1] for x, _, at, _ in self.parts)

    def shape(self, at, w, h, hf, vf):
        at = at.reshape(h, w) if self.ch.linear else at.reshape(h // 8, w // 8, 8, 8).swapaxes(1, 2).reshape(h, w)
        return at[::-1 if vf else 1, ::-1 if hf else 1]

    def rgba(self):
        out = np.zeros((*self.size, 4), np.uint8)
        for x, y, at, c in reversed(self.parts):
            v = self.px[at]
            part = out[y:y + at.shape[0], x:x + at.shape[1]]
            part[v > 0, :3] = self.pal[v + c][v > 0]
            part[v > 0, 3] = 255
        return out

    def put(self, change):
        """Draws a gfx/art picture (see the top)."""
        if change.shape[:2] != self.size:
            raise ValueError(f"the picture is {change.shape[1]}x{change.shape[0]}, wants {self.size[1]}x{self.size[0]}")
        todo = change[:, :, 3] == 255
        for x, y, at, c in self.parts:  # the front sprite takes a new colour, every sprite below it keeps out of the way
            here = change[y:y + at.shape[0], x:x + at.shape[1]]
            self.px[at[here[:, :, 3] == 1]] = 0
            mine = todo[y:y + at.shape[0], x:x + at.shape[1]]
            if mine.any():
                bank = self.pal[c + 1:c + 16] if self.ch.bpp == 4 else self.pal[1:]
                want, which = np.unique(here[mine][:, :3], axis=0, return_inverse=True)
                near = ((want[:, None].astype(np.int32) - bank[None]) ** 2 * [3, 6, 1]).sum(2).argmin(1) + 1
                self.px[at[mine]] = near[which.reshape(-1)]
                mine[:] = False
        if todo.any():
            raise ValueError("colour where the picture has no sprite")

    def contents(self):
        px = self.px
        raw = bytes((px[::2] | px[1::2] << 4).astype(np.uint8)) if self.ch.bpp == 4 else px.astype(np.uint8).tobytes()
        return resized(self.data, b"RAHC", raw)


def names(pattern="*"):
    """Names with a picture in gfx/art/."""
    have = sorted(p.relative_to(ART).with_suffix("").as_posix() for p in ART.rglob("*.png"))
    return [n for n in have if fnmatch.fnmatch(n, pattern)]


def edits(fs, new=None):
    """{file: contents} with every picture of gfx/art/ in it."""
    out = dict(new or {})
    for name in names():
        pic = Picture(fs, name, out)
        pic.put(np.array(Image.open(ART / f"{name}.png").convert("RGBA")))
        out[pic.file] = pic.contents()
    return out


def change(jp, en):
    """The gfx/art form of the difference between two RGBA pictures."""
    out = np.zeros_like(jp)
    solid = en[:, :, 3] >= 128
    differs = (jp[:, :, 3] > 0) != solid
    differs |= solid & (jp[:, :, :3] != en[:, :, :3]).any(2)
    out[differs & solid] = np.dstack([en[:, :, :3], np.full(en.shape[:2], 255, np.uint8)])[differs & solid]
    out[differs & ~solid, 3] = 1
    return out


def save(path, a):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(path, optimize=True)


def original():
    import ndspy.rom

    import build
    import unpack
    return unpack.files(ndspy.rom.NintendoDSRom(build.ROM.read_bytes()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["export", "import", "show"])
    ap.add_argument("names", nargs="+")
    a = ap.parse_args()
    fs = original()
    files = {re.sub(r"\.[^.]+$", "", n[4:]) for n in fs if n.startswith("gra/")}
    todo = []
    for pattern in a.names:
        stem, _, cell = pattern.partition("@")
        hits = sorted(f for f in files if fnmatch.fnmatch(f.lower(), stem.lower()))
        if not hits:
            raise SystemExit(f"no file {stem}")
        todo += [h + ("@" + cell if cell else "") for h in hits]
    for name in dict.fromkeys(todo):
        pic = Picture(fs, name)
        jp = pic.rgba()
        en = WORK / "en" / f"{name}.png"
        if a.cmd == "export":
            save(WORK / "jp" / f"{name}.png", jp)
            if not en.exists():
                save(en, jp)
            print(f"{name}: {jp.shape[1]}x{jp.shape[0]}")
            continue
        if a.cmd == "import":
            save(ART / f"{name}.png", change(jp, np.array(Image.open(en).convert("RGBA"))))
        if not (ART / f"{name}.png").exists():
            print(f"{name}: nothing in gfx/art")
            continue
        pic.put(np.array(Image.open(ART / f"{name}.png").convert("RGBA")))
        both = [Image.new("RGB", (jp.shape[1], jp.shape[0]), nitro.BACK) for _ in range(2)]
        for im, px in zip(both, (jp, pic.rgba())):
            im.paste(Image.fromarray(px), (0, 0), Image.fromarray(px))
        wide = jp.shape[1] > jp.shape[0]
        sheet = Image.new("RGB", (jp.shape[1] * (1 if wide else 2) * 3, jp.shape[0] * (2 if wide else 1) * 3 + 6), (255, 0, 255))
        for i, im in enumerate(both):
            big = im.resize((im.width * 3, im.height * 3), 0)
            sheet.paste(big, (0, i * (big.height + 6)) if wide else (i * big.width, 0))
        out = WORK / f"{name}.png"
        out.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(out)
        print(f"{name}: {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
