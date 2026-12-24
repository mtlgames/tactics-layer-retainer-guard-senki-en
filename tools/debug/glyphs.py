"""glyphs.py: is the text in a shot of the message box the text of the script? Used by view.py --check.

Draws each line with the built ROM's own Font12 and looks for exactly that ink in the box: every pixel of it there, and no
other pixel that is not paper. The place is the original's: three lines 14 pixels apart, x 56 beside the portrait; without
one (kind 1) each line is centred on 128."""
import re
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import nftr
import unpack

CODE = re.compile(rb"@[a-z]+\d*>")
NAMES = {b"@un>": "Takumi".encode(), b"@tn>": b"Litina Guards"}
TOP, PITCH, LEFT = 319, 14, 56  # shot pixels (both screens): first line's cell, line distance, x beside the portrait
AREA = (56, 317, 256, 361)  # where text may be; the page arrow blinks below
ARROW = (230, 360)  # from here on right and down the arrow is


def codes(raw):
    out, i = [], 0
    while i < len(raw):
        n = 2 if raw[i] >= 0x81 and not 0xA0 <= raw[i] <= 0xDF else 1
        out.append(int.from_bytes(raw[i:i + n], "big"))
        i += n
    return out


class Text:
    def __init__(self, font):
        self.font = nftr.Font(font)
        self.cells = {}

    def cell(self, code):
        if code not in self.cells:
            f = self.font
            g = f.glyph(code)
            if g is None:
                return None
            rows = np.array([[c == "#" for c in r] for r in f.rows(code)])
            self.cells[code] = rows, f.widths[g][0], 12 if code > 0xFF else f.widths[g][2]
        return self.cells[code]

    def line(self, raw):
        """(ink as a 2-D mask, width)"""
        raw = CODE.sub(b"", re.sub(rb"@[ut]n>", lambda m: NAMES[m[0]], raw))
        ink, x = np.zeros((self.font.h, 320), bool), 0
        for code in codes(raw):
            c = self.cell(code)
            if c is None:
                raise ValueError(f"no glyph {code:x}")
            rows, left, step = c
            ink[:, x + max(left, 0):x + max(left, 0) + rows.shape[1]] |= rows
            x += step
        return ink, x


def ink(path):
    """What is not paper in the text area, as a mask of the whole shot."""
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    x0, y0, x1, y1 = AREA
    part = a[y0:y1, x0:x1]
    colours, n = np.unique(part.reshape(-1, 3), axis=0, return_counts=True)
    paper = colours[n.argmax()]
    out = np.zeros(a.shape[:2], bool)
    out[y0:y1, x0:x1] = np.abs(part - paper).sum(axis=2) > 60
    out[ARROW[1]:, ARROW[0]:] = False
    return out


def expected(text, lines, centred, shape):
    out = np.zeros(shape, bool)
    for k, raw in enumerate(lines):
        mask, w = text.line(raw)
        x = 128 - w // 2 if centred else LEFT
        y = TOP + k * PITCH
        out[y:y + mask.shape[0], x:min(256, x + mask.shape[1])] |= mask[:, :256 - x]
    out[ARROW[1]:, ARROW[0]:] = False
    return out


def check(rom, shots, workers=6):
    """{id: what is wrong} of [(shot, (id, lines, speaker, kind))]."""
    font = unpack.files(rom)["font/Font12.NFTR"]
    parts = [shots[k:k + 400] for k in range(0, len(shots), 400)]
    if len(parts) < 2:
        return part(font, shots)
    with ProcessPoolExecutor(workers) as ex:
        return {i: why for bad in ex.map(part, [font] * len(parts), parts) for i, why in bad.items()}


def part(font, shots):
    text, bad = Text(font), {}
    for path, (i, lines, _, kind) in shots:
        if not path.exists():
            continue
        have, best = ink(path), None
        for centred in (kind[:2] not in ("", "00"), kind[:2] in ("", "00")):
            want = expected(text, lines, centred, have.shape)
            lost, extra = int((want & ~have).sum()), int((have & ~want).sum())
            if best is None or lost + extra < sum(best):
                best = lost, extra
            if not any(best):
                break
        if any(best):
            bad[i] = f"{best[0]} pixels missing, {best[1]} too many"
    return bad
