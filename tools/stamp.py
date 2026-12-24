"""stamp.py: two short lines on a square button (40x40) that stay readable when the game draws the button at three quarters.

The contest shows a button nobody has chosen 30 pixels wide, and every fourth row and column is left out (LOST). The original's
kanji have strokes of two pixels, thin letters lose whole strokes. So each letter goes where no stroke of it is on such a row or
column, and capitals are nine rows high instead of ten. gfx.py calls draw() for labels with `stamp` in the column `font`."""
import itertools

import numpy as np

SIZE, FACE = 40, (5, 29)  # of the button; first column and width of its face
FIRST, PITCH = 10, 13  # row the small letters of line one start on, distance of the lines: a row left out follows either line's
ALONE = 16  # the same for a word on its own: no bar of its letters is on row 15, 20 or 24
SPACE = 3
STEP = 341  # 4/3 in 1/256, counted from the middle; matches the contest's two buttons pixel for pixel (20 goes, not 19)
LOST = set(range(SIZE)) - {SIZE // 2 - 1 - (STEP * d >> 8) for d in range(-15, 15)}


def lost(at, n):
    """The rows or columns of a letter at `at`, `n` long, that the small button leaves out."""
    return [k - at for k in range(at, at + n) if k in LOST]


def letter(font, c):
    g = np.delete(np.array(font.glyphs[c]) == 3, font.top + (5 if c in "ij" else 2), 0)  # not the gap under the dot
    used = np.nonzero(g.any(0))[0]
    return g[:, used[0]:used[-1] + 1]


def damage(g, x, y):
    """Ink of the letter that vanishes: on a line left out, with none beside it."""
    out = 0
    for a, at in ((g.T, x), (g, y)):
        a = np.pad(a, ((1, 1), (0, 0)))
        out += sum(int((a[k + 1] & ~a[k] & ~a[k + 2]).sum()) for k in lost(at, len(a) - 2))
    return out


def line(font, text, y):
    """[(letter, x)] with the least damage, evenly spaced, near the middle."""
    seq = [letter(font, c) for c in text.replace(" ", "")]
    ends = set(itertools.accumulate(len(w) for w in text.split(" ")[:-1]))  # letters before a space
    ink, best = sum(g.shape[1] for g in seq), None
    harm = [{x: damage(g, x, y) for x in range(FACE[0], sum(FACE))} for g in seq]
    for gaps in itertools.product((1, 2, 3), repeat=len(seq) - 1):
        steps = [g + SPACE * (i + 1 in ends) for i, g in enumerate(gaps)]
        w = ink + sum(steps)
        for x0 in range(FACE[0], sum(FACE) - w + 1):
            x, cost, at = x0, abs(x0 + w / 2 - SIZE / 2) / 2 + (max(gaps) - min(gaps)) * .3, []
            for i, g in enumerate(seq):
                at.append(x)
                cost += harm[i][x]
                x += g.shape[1]
                if i < len(steps):
                    cost += 30 * (len(lost(x, steps[i])) == steps[i])  # two letters would touch
                    x += steps[i]
            if best is None or cost < best[0]:
                best = cost, at
    if best is None:
        raise ValueError(f"{text!r} does not fit {FACE[1]} px")
    return list(zip(seq, best[1]))


def rows(font, text):
    """[(words, row of the button its letters start on)] of the lines."""
    lines = text.split("|")
    return [(words, (ALONE if len(lines) == 1 else FIRST + n * PITCH) - 2 - font.top) for n, words in enumerate(lines)]


def draw(font, text):
    """The ink of the lines (`|` between them) on the whole button."""
    out = np.zeros((SIZE, SIZE), bool)
    for words, y in rows(font, text):
        for g, x in line(font, words, y):
            out[y:y + len(g), x:x + g.shape[1]] |= g
    return out
