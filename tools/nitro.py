"""nitro.py: decode Nintendo DS graphics files (NCGR/NCBR, NCLR, NCER, NSCR, LZ11) and render them to PNG.

    python -X utf8 tools/nitro.py sheets GFXDIR OUTDIR [--only REGEX] [--skip REGEX]

`sheets` walks an unpacked filesystem and draws every image as the game assembles it: through its .NCER cells (one
picture per cell) or .NSCR map when a file of the same name exists, else as the plain tile or bitmap sheet. Pictures
are packed into labelled contact sheets OUTDIR/<nnn>.png, with OUTDIR/index.tsv naming what each sheet holds and
OUTDIR/skipped.tsv listing every file that could not be drawn (nothing is dropped silently).
"""
import argparse
import re
import struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OBJ = {0: [(8, 8), (16, 16), (32, 32), (64, 64)], 1: [(16, 8), (32, 8), (32, 16), (64, 32)],
       2: [(8, 16), (8, 32), (16, 32), (32, 64)]}
BACK = (72, 88, 104)


def lz11(d):
    """Decompress a BIOS-style LZ11 stream (first byte 0x11)."""
    if d[0] != 0x11:
        raise ValueError("not LZ11")
    n = d[1] | d[2] << 8 | d[3] << 16
    out = bytearray()
    i = 4
    while len(out) < n:
        flags = d[i]
        i += 1
        for bit in range(7, -1, -1):
            if len(out) >= n:
                break
            if not flags >> bit & 1:
                out.append(d[i])
                i += 1
                continue
            t = d[i] >> 4
            if t == 0:
                length = ((d[i] & 15) << 4 | d[i + 1] >> 4) + 0x11
                disp = (d[i + 1] & 15) << 8 | d[i + 2]
                i += 3
            elif t == 1:
                length = ((d[i] & 15) << 12 | d[i + 1] << 4 | d[i + 2] >> 4) + 0x111
                disp = (d[i + 2] & 15) << 8 | d[i + 3]
                i += 4
            else:
                length = t + 1
                disp = (d[i] & 15) << 8 | d[i + 1]
                i += 2
            if disp + 1 > len(out):
                raise ValueError("back-reference before start")
            src = out[-disp - 1:][:length]  # shorter than the match when it overlaps itself: then it repeats
            out += (src * (length // len(src) + 1))[:length]
    return bytes(out[:n])


def load(path):
    d = Path(path).read_bytes()
    return lz11(d) if d[:1] == b"\x11" else d


def blocks(d):
    """{tag: payload after the 8-byte block header} of a Nitro file."""
    out = {}
    o = struct.unpack_from("<H", d, 12)[0]
    for _ in range(struct.unpack_from("<H", d, 14)[0]):
        tag, size = d[o:o + 4], struct.unpack_from("<I", d, o + 4)[0]
        out[tag] = d[o + 8:o + size]
        o += size
    return out


def palette(d):
    p = blocks(d)[b"TTLP"]
    off = struct.unpack_from("<I", p, 12)[0]
    raw = p[off:]
    v = np.frombuffer(raw[:len(raw) // 2 * 2], "<u2").astype(np.int32)
    return np.stack([(v & 31) * 255 // 31, (v >> 5 & 31) * 255 // 31, (v >> 10 & 31) * 255 // 31], 1).astype(np.uint8)


class Chars:
    """Pixels of an NCGR/NCBR: .bpp, .linear, .w/.h in tiles (None when the file does not say)."""

    def __init__(self, d):
        c = blocks(d)[b"RAHC"]
        h, w, depth, self.mapping, flags, size, off = struct.unpack_from("<HHIIIII", c)
        self.bpp = 4 if depth == 3 else 8
        self.linear = bool(flags & 1)
        self.w, self.h = (None, None) if w == 0xFFFF else (w, h)
        raw = np.frombuffer(c[off:off + size], np.uint8)
        self.px = np.stack([raw & 15, raw >> 4], 1).reshape(-1) if self.bpp == 4 else raw
        self.tiles = len(self.px) // 64

    def sheet(self, width=None):
        w = width or self.w or min(32, max(1, self.tiles))
        if self.linear:
            h = len(self.px) // (w * 8)
            return self.px[:h * w * 8].reshape(h, w * 8)
        h = -(-self.tiles // w)
        t = np.zeros((h * w, 8, 8), np.uint8)
        t[:self.tiles] = self.px[:self.tiles * 64].reshape(-1, 8, 8)
        return t.reshape(h, w, 8, 8).swapaxes(1, 2).reshape(h * 8, w * 8)


def cells(d):
    """[[(x, y, w, h, tile, pal, hflip, vflip, bpp8)]], the mapping mode of an NCER, and each cell's byte offset into
    the image (cells of an animation can each upload their own slice to the same VRAM: tile numbers count from it)."""
    b = blocks(d)[b"KBEC"]
    n, ext, off, mode, transfer = struct.unpack_from("<HHIII", b)
    size = 16 if ext & 1 else 8
    base_at = [0] * n
    if transfer:
        first = transfer + struct.unpack_from("<I", b, transfer + 4)[0]
        base_at = [struct.unpack_from("<I", b, first + i * 8)[0] for i in range(n)]
    out = []
    for i in range(n):
        cnt, _, o = struct.unpack_from("<HHI", b, off + i * size)
        base = off + n * size + o
        objs = []
        for k in range(cnt):
            a0, a1, a2 = struct.unpack_from("<HHH", b, base + k * 6)
            if a0 >> 8 & 3 == 2 or a0 >> 14 == 3:
                continue
            w, h = OBJ[a0 >> 14][a1 >> 14]
            y, x = a0 & 255, a1 & 511
            affine = a0 >> 8 & 1
            if a0 >> 8 & 3 == 3:  # double-size: x, y name the corner of a box twice the sprite's size
                x, y = x + w // 2 & 511, y + h // 2 & 255
            objs.append((x - 512 if x > 255 else x, y - 256 if y > 127 else y, w, h, a2 & 1023, a2 >> 12,
                         0 if affine else a1 >> 12 & 1, 0 if affine else a1 >> 13 & 1, a0 >> 13 & 1))
        out.append(objs)
    return out, mode, base_at


def draw_cell(objs, mode, ch, pal, base=0):
    if not objs:
        return None
    x0, y0 = min(o[0] for o in objs), min(o[1] for o in objs)
    x1, y1 = max(o[0] + o[2] for o in objs), max(o[1] + o[3] for o in objs)
    im = np.zeros((y1 - y0, x1 - x0, 3), np.uint8)
    im[:] = BACK
    if mode > 3:
        raise ValueError("2D-mapped cells: not used by this game, not implemented")
    for x, y, w, h, tile, p, hf, vf, _ in reversed(objs):
        start = ((tile << mode) * 32 + base) * 8 // ch.bpp
        part = np.zeros(w * h, np.uint8)
        src = ch.px[start:start + w * h]
        part[:len(src)] = src
        if ch.linear:  # each sprite is its own w x h bitmap
            part = part.reshape(h, w)
        else:
            part = part.reshape(h // 8, w // 8, 8, 8).swapaxes(1, 2).reshape(h, w)
        if hf:
            part = part[:, ::-1]
        if vf:
            part = part[::-1]
        idx = part.astype(np.int32) + (p * 16 if ch.bpp == 4 else 0)
        rgb = pal[np.minimum(idx, len(pal) - 1)]
        dst = im[y - y0:y - y0 + h, x - x0:x - x0 + w]
        dst[part > 0] = rgb[part > 0]
    return Image.fromarray(im)


def draw_map(d, ch, pal):
    b = blocks(d)[b"NRCS"]
    w, h = struct.unpack_from("<HH", b)
    n = struct.unpack_from("<I", b, 8)[0]
    m = np.frombuffer(b[12:12 + n], "<u2").astype(np.int32)
    tw, th = w // 8, h // 8
    t = ch.px[:ch.tiles * 64].reshape(-1, 8, 8)
    im = np.zeros((h, w, 3), np.uint8)
    for i, e in enumerate(m[:tw * th]):
        k = e & 1023
        if k >= len(t):
            continue
        px = t[k]
        if e >> 10 & 1:
            px = px[:, ::-1]
        if e >> 11 & 1:
            px = px[::-1]
        idx = px.astype(np.int32) + ((e >> 12) * 16 if ch.bpp == 4 else 0)
        y, x = i // tw * 8, i % tw * 8
        im[y:y + 8, x:x + 8] = pal[np.minimum(idx, len(pal) - 1)]
    return Image.fromarray(im)


def draw_sheet(ch, pal):
    px = ch.sheet()
    return Image.fromarray(pal[np.minimum(px, len(pal) - 1)])


def pictures(path):
    """[(label, image)] of one NCGR/NCBR, drawn through its cells or map when they exist."""
    path = Path(path)
    stem = path.name.rsplit(".", 1)[0]
    names = {p.name.lower(): p for p in path.parent.iterdir()}
    find = lambda s, e: names.get(f"{s}.{e}".lower())
    pals = [p for n, p in sorted(names.items()) if n.endswith(".nclr")]
    pf = (find(stem, "nclr") or find(stem.replace("_LZ", ""), "nclr") or find(re.sub(r"_\d+$", "", stem), "nclr")
          or (pals[0] if pals else None))
    grey = np.stack([np.arange(256, dtype=np.uint8)] * 3, 1)
    pal = palette(load(pf)) if pf else grey
    ch = Chars(load(path))
    shared = re.sub(r"\d{3}$", "000", stem)  # ContestName001..021 all use ContestName000.NCER
    cer, scr = find(stem, "ncer") or find(shared, "ncer"), find(stem, "nscr")
    if re.match(r"Face\d", stem):  # portraits: Face01_03.NCGR + Face01.NCLR through the shared FaceLeft.NCER
        cer = find("FaceLeft", "ncer")
    if scr:
        return [(stem, draw_map(load(scr), ch, pal))]
    if cer:
        cs, mode, at = cells(load(cer))
        out = [(f"{stem}#{i}", draw_cell(c, mode, ch, pal, at[i])) for i, c in enumerate(cs)]
        return out
    return [(stem, draw_sheet(ch, pal))]


def _job(args):
    root, p = args
    try:
        rel = p.parent.relative_to(root).as_posix()
        return p, [(f"{rel}/{n}", im) for n, im in pictures(p)], None
    except Exception as e:
        return p, [], f"{type(e).__name__}: {e}"


def sheets(root, out, only, skip, width=1024, height=1000):
    root, out = Path(root), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    files = [p for p in sorted(root.rglob("*")) if p.suffix.upper() in (".NCGR", ".NCBR")]
    files = [p for p in files if (not only or re.search(only, p.as_posix())) and not (skip and re.search(skip, p.as_posix()))]
    page, x, y, row, n = None, 0, 0, 0, 0
    index, bad, empty = [], [], 0

    def flush():
        if page:
            page.save(out / f"{n:03d}.png")

    with ProcessPoolExecutor(max_workers=6) as ex:  # one pool at a time: several full-size pools ran out of memory
        for p, pics, err in ex.map(_job, [(root, p) for p in files], chunksize=8):
            if err:
                bad.append(f"{p.relative_to(root).as_posix()}\t{err}\n")
            for label, im in pics:
                if im is None:
                    empty += 1
                    continue
                w, h = max(im.width, 40) + 4, im.height + 14
                if page is None or x + w > width:
                    x, y, row = 0, y + row, 0
                if page is None or y + h > height:
                    flush()
                    n += 1
                    page, x, y, row = Image.new("RGB", (width, max(height, h)), BACK), 0, 0, 0
                page.paste(im, (x, y + 11))
                ImageDraw.Draw(page).text((x, y), label.rsplit("/", 1)[-1][-max(6, w // 6):], fill=(255, 255, 0))
                index.append(f"{n:03d}\t{label}\t{x},{y + 11}\t{im.width}x{im.height}\n")
                x, row = x + w, max(row, h)
    flush()
    (out / "index.tsv").write_text("".join(index), encoding="utf-8")
    (out / "skipped.tsv").write_text("".join(bad), encoding="utf-8")
    print(f"{len(files)} files, {len(index)} pictures, {n} sheets, {len(bad)} not drawn (skipped.tsv), "
          f"{empty} cells without sprites")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sheets")
    s.add_argument("root")
    s.add_argument("out")
    s.add_argument("--only")
    s.add_argument("--skip")
    a = ap.parse_args()
    sheets(a.root, a.out, a.only, a.skip)


if __name__ == "__main__":
    main()
