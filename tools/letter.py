"""letter.py: draws the English lettering of the pictures in gfx/art/ (keyboards, location cards, calendar, logos, tutorial pictures).

    python -X utf8 tools/letter.py [NAME ..]    draws from the player's ROM: work/gfx/art/en/<NAME>.png, gfx/art/<NAME>.png and a
                                                comparison work/gfx/art/<NAME>.png; NAME as in tools/art.py, `*` allowed

RECIPES has one function per picture: it takes the old lettering out of a Canvas and writes the new. Only this tool needs OpenCV; the
build reads the finished pictures (tools/art.py). Fonts: fonts/ofl/ (licences beside them, docs/fonts.md)."""
import fnmatch
import sys
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art
import engine
import gfx

ROOT = Path(__file__).resolve().parents[1]
Z = 8  # letters are drawn this many times too big, then made smaller
FONTS = {"round": ("Baloo2", b"ExtraBold"), "comic": ("Bangers", None), "block": ("Bungee", None), "brush": ("KaushanScript", None),
         "wave": ("Knewave", None), "narrow": ("Oswald", b"Bold"), "pixel": ("PixelifySans", b"Bold"), "east": ("Shojumaru", None)}


def face(name, size=200):
    file, variant = FONTS[name]
    f = ImageFont.truetype(str(ROOT / "fonts" / "ofl" / f"{file}.ttf"), size)
    if variant:
        f.set_variation_by_name(variant)
    return f


class Canvas:
    def __init__(self, jp):
        self.jp = jp
        self.px = jp.copy()
        self.h, self.w = jp.shape[:2]

    def mask(self, *areas):
        """Areas: (x0, y0, x1, y1) or a list of corner points."""
        im = Image.new("1", (self.w, self.h))
        for a in areas:
            if isinstance(a, tuple):
                ImageDraw.Draw(im).rectangle((a[0], a[1], a[2] - 1, a[3] - 1), fill=1)
            else:
                ImageDraw.Draw(im).polygon(a, fill=1)
        return np.array(im)

    def clear(self, *areas):
        self.px[self.mask(*areas) if areas else slice(None)] = 0

    def fill(self, colour, *areas):
        self.px[self.mask(*areas)] = (*colour, 255)

    def column(self, area, x):
        """Each row of the area takes the colour it has at column x."""
        m = self.mask(area)
        self.px[m] = np.broadcast_to(self.px[:, x:x + 1], self.px.shape)[m]

    def disc(self, colour, x, y, r):
        yy, xx = np.mgrid[:self.h, :self.w]
        self.px[(xx - x) ** 2 + (yy - y) ** 2 <= r * r] = (*colour, 255)

    def line(self, colour, points, width=1):
        im = Image.fromarray(self.px)
        ImageDraw.Draw(im).line(points, fill=(*colour, 255), width=width)
        self.px = np.array(im)

    def heal(self, *areas, near=None, grow=1, solid=False):
        """The areas are filled in softly from what is around them, transparent where that is (solid: never, for banners); near: only pixels
        of these colours (r, g, b, distance), and `grow` pixels around them."""
        m = self.mask(*areas)
        if near:
            ink = np.zeros_like(m)
            for *c, d in near:
                ink |= (np.abs(self.px[:, :, :3].astype(int) - c).sum(2) <= d) & (self.px[:, :, 3] > 0)
            k = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * grow + 1,) * 2)
            m &= cv2.dilate(ink.astype(np.uint8), k) > 0
        alpha = self.px[:, :, 3:] / 255.0
        soft = np.dstack([self.px[:, :, :3] * alpha, alpha])
        soft[m] = 0
        if solid:  # a banner: its one-pixel frame must not run into the picture
            soft[[0, -1]] = 0
            soft[:, [0, -1]] = 0
        for size, rounds in ((31, 40), (9, 150), (3, 300)):  # diffusion, from coarse to fine
            for _ in range(rounds):
                soft[m] = cv2.blur(soft, (size, size), borderType=cv2.BORDER_REPLICATE)[m]
        stays = m & (solid | (soft[:, :, 3] >= 0.5))
        self.px[m] = 0
        self.px[stays, :3] = np.clip(soft[stays, :3] / np.maximum(soft[stays, 3:], 1e-6) + 0.5, 0, 255).astype(np.uint8)
        self.px[stays, 3] = 255

    def text(self, text, x, y, h, w=None, most=None, font="round", fill=(255, 255, 255), strokes=(), turn=0, lean=0, sharp=False):
        """text with its middle at x, y (halfway up the capitals). h: height of the capitals; w: width, else what the font has, but
        never over `most` (then both shrink). fill: a colour or a list of colours from top to bottom. strokes: [(width, colour)],
        outermost first, widths from the edge of the letter. turn: degrees, counterclockwise. lean: slant, 0.2 = italic."""
        f = face(font)
        x0, y0, x1, y1 = f.getbbox(text, anchor="ls")
        _, top, _, _ = f.getbbox("H", anchor="ls")
        big = Image.new("L", (x1 - x0, y1 - y0))
        ImageDraw.Draw(big).text((-x0, -y0), text, font=f, fill=255, anchor="ls")
        sy = h / -top
        sx = w / (x1 - x0) if w else sy
        if most and sx * (x1 - x0) > most:
            sy *= most / (sx * (x1 - x0))
            sx = most / (x1 - x0)
        # from the letters' picture to the canvas, Z times enlarged
        a = np.radians(turn)
        shape = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) @ np.array([[1, -lean], [0, 1]]) @ np.diag([sx, sy]) * Z
        mid = np.array([(x1 - x0) / 2, top / 2 - y0])
        move = np.array([x, y]) * Z - shape @ mid
        size = self.w * Z, self.h * Z
        ink = cv2.warpAffine(np.array(big), np.column_stack([shape, move]), size, flags=cv2.INTER_AREA)
        rows = (np.arange(size[1]) / Z - y) / (sy * -top) + 0.5
        stops = np.array(fill if isinstance(fill, list) else [fill, fill], float)
        shade = np.stack([np.interp(rows * (len(stops) - 1), range(len(stops)), stops[:, k]) for k in range(3)], 1)
        layers = []
        for r, colour in strokes:
            k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * r * Z) + 1,) * 2)
            layers.append((cv2.dilate(ink, k), np.broadcast_to(np.array(colour, float), (size[1], 3))))
        out = self.px.astype(float) / [255, 255, 255, 255]
        out[:, :, :3] *= out[:, :, 3:]
        for m, colour in layers + [(ink, shade)]:
            alpha = cv2.resize(m, (self.w, self.h), interpolation=cv2.INTER_AREA)[:, :, None] / 255
            if sharp:
                alpha = (alpha >= 0.5).astype(float)
            c = colour.reshape(self.h, Z, 3).mean(1)[:, None] / 255
            out[:, :, :3] = out[:, :, :3] * (1 - alpha) + c * alpha
            out[:, :, 3:] = out[:, :, 3:] * (1 - alpha) + alpha
        solid = out[:, :, 3] >= 0.5
        self.px[solid, :3] = np.clip(out[solid, :3] / out[solid, 3:] * 255 + 0.5, 0, 255).astype(np.uint8)
        self.px[solid, 3] = 255
        self.px[~solid] = 0

    def game_text(self, font, text, x, y, colour):
        """In a font of the game (gfx.fonts), without outline: left edge x, top of the capitals y."""
        a, top = font.draw(text)
        for r, c in zip(*np.nonzero(a == 3)):
            self.px[y + r - top, x + c - 1] = (*colour, 255)
        return x + a.shape[1]


RECIPES = {}


def recipe(*names):
    def keep(f):
        for n in names:
            RECIPES[n] = f
        return f
    return keep


# ---- name entry: the letters of the game's own two Latin keyboards, laid out as in engine.PAGES ----
PAPER, KEY_INK = (255, 238, 172), (82, 49, 41)
KEYS = [(2 + 16 * c, 56 + 16 * r) for r in range(6) for c in range(11)]


@recipe("bg/hiragana", "bg/katakana", "bg/eisuu_large", "bg/eisuu_small")
def keyboard(c, name, env):
    page = engine.PAGES[{"bg/hiragana": 0, "bg/katakana": 3}.get(name, 6)]
    source = {}
    for sheet, letters in (("bg/eisuu_large", "ABCDE12345.FGHIJ67890.KLMNO......PQRST......UVWXY!?+-..Z"),
                           ("bg/eisuu_small", "abcde......fghij......klmno......pqrst......uvwxy......z")):
        jp = env.jp(sheet)
        source |= {k: jp[y:y + 16, x:x + 16] for k, (x, y) in zip(letters, KEYS) if k != "."}
    c.fill(PAPER, (3, 57, 178, 154))
    for r, row in enumerate(page):
        for k, letter in enumerate(row):
            x, y = KEYS[r * 11 + k]
            if letter == engine.SPACE[0]:
                c.game_text(env.fonts["bold"], "Space", x - 2, y + 4, KEY_INK)
            elif letter != " ":
                c.px[y:y + 16, x:x + 16] = source[letter]


# ---- location cards ----
PLACES = {
    0: "Schoolyard", 1: "Classroom", 2: "Rooftop", 3: "Hallway", 4: "Student Council Room", 5: "Akizuki Shrine", 6: "Park",
    7: "Reception Desk", 8: "Consulting Room", 9: "Hirasaka Shopping Street", 10: "Nogawa Laundry", 11: "Akigahara Electric Town",
    12: "Gamerssu", 13: "Contest Hall", 14: "Riverside", 15: "Cafe", 16: "Kitchen", 17: "Residential Street", 18: "Home", 19: "My Room",
    20: "Akizuki Dojo", 21: "Hirasaka Library", 22: "Sports Field", 23: "Eriko's Room", 24: "Forest Clearing",
    25: "Hirasaka General Hospital", 26: "Backstage", 27: "Back Alley", 31: "Training Hill", 32: "Windrest Shore", 33: "Twin Cliff Hill",
    34: "Parched River", 35: "Gale Canyon", 36: "Dream River", 37: "Eternal Plain", 38: "Silent Marsh", 39: "Warrior Wood",
    40: "Prosperity Town", 41: "Litina Shell", 42: "Litina Shell - Passage", 46: "Castle of Ruin", 47: "Ascension Corridor",
    48: "Hall of Tyranny", 49: "Hall of Chaos"}


@recipe(*(f"bgimg/place/Place{n:02}_LZ" for n in PLACES))
def place(c, name, env):
    solid = c.jp[c.jp[:, :, 3] > 0]
    body = next(k for k, _ in Counter(map(tuple, solid[:, :3].tolist())).most_common() if sum(k) < 700)
    rim = tuple((v + 255) // 2 for v in body)
    c.clear()
    c.text(PLACES[int(name[-5:-3])], 128, 96, 17, most=236, strokes=[(4, rim), (3.2, body)])


# ---- next-day calendar ----
@recipe(*(f"calendar/effect_nextday@{n}" for n in range(1, 8)))
def day(c, name, env):
    n = int(name[-1]) - 1
    page = (12, 40, 73, 99)
    ink = Counter(map(tuple, c.jp[45:95, 15:70, :3].reshape(-1, 3).tolist())).most_common(2)
    ink = min((k for k, _ in ink), key=sum)
    c.fill((255, 255, 255), page)
    c.text("SUN MON TUE WED THU FRI SAT".split()[n], 42.5, 70, 36, w=54, font="round", fill=ink)


# ---- battle shouts ----
CREAM, RED = (255, 247, 230), (214, 66, 49)


@recipe("effect/034/effect@15_4-6", "effect/034/effect@18_2")
def shout(c, name, env):
    c.clear()
    if c.w == 64:
        c.text("WAH", 32, 26, 28, w=56, font="round", fill=CREAM, strokes=[(2.5, RED)], turn=8)
    else:
        c.text("WAH", 16, 16, 14, w=27, font="round", fill=CREAM, strokes=[(1.5, RED)], turn=8)


@recipe("effect/181/effect@15", "effect/181/effect@16")
def slap(c, name, env):
    c.clear()
    c.text({"5": "SLAP", "6": "WHAP"}[name[-1]], 16, 8, 10, w=28, font="round", fill=CREAM, strokes=[(1.5, RED)], turn=4)


# ---- pictures of menus in the tutorial ----
LISTS = {
    (0, 1, 2): ["Rabbit", "Maid Headband", "Ciao", "Linchpin", "Seriko"],
    (3, 4): ["Eagle Wear", "Loser Tracksuit", "Tennis Wear", "Stretch", "Sleeveless"],
    (5, 6): ["No Equipment", "Pumps", "Shoes", "Blue Shoes", "Indoor Shoes"],
    (7,): ["Baseball", "Tracksuit", "Tennis", "Teacher", "Bunny Girl"],
    (8, 9): ["Middle Schooler", "Grade Schooler", "Kindergartner", "Bloomers", "Judo"],
    (10,): ["No Equipment", "Newspaper", "Futon Beater", "Bamboo Sword", "Blade"],
    (100, 101): ["Shrine Maiden", "Nurse", "Doctor", "Queen", "Knit"],
    (102,): ["Shrine Maiden", "Nurse", "", "", "Knit"],
    (103, 104): ["Nothing Equipped", "Angel Cure", "Angel Heal"],
}


@recipe(*(f"bgimg/tutorial/Tutorial{n:03}_LZ" for k in LISTS for n in k))
def menu(c, name, env):
    n = int(name[-6:-3])
    small = env.fonts["small"]

    def line(text, x, y, right, clean, ink=None):
        """The name at x, y, over the old one, whose darkest colour is the ink. clean: a column with the paper alone."""
        old = c.jp[y:y + 12, x:right, :3].reshape(-1, 3)
        ink = ink or tuple(int(v) for v in old[old.sum(1).argmin()])
        c.column((x - 1, y, right, y + 12), clean)
        c.game_text(small, text, x, y + 1, ink)

    for k, text in enumerate(next(v for key, v in LISTS.items() if n in key)):
        if text:
            line(text, 36, 24 + 27 * k, 118 if n < 103 else 119, 118)
    if n == 102:
        c.column((35, 79, 96, 80), 100)  # the band hides the third name and the top of the fourth
        line("Queen", 36, 105, 96, 100)
        c.px[80:112] = c.jp[80:112]
        line("Learned Angel Cure", 48, 88, 190, 200)
    if n >= 103:
        line("Forget", 212, 154, 243, 210, (115, 65, 49))
    if n == 104:
        line("Angel Cure", 170, 51, 249, 168)


BARS = {3: "Maid Headband", 10: "Sleeveless", 17: "Pumps", 27: "Bloomers", 34: "Futon Beater", 39: "Nurse", 46: "Angel Cure"}


@recipe(*(f"common/Common_Tutorial@{n}_4-8" for n in BARS))
def bar(c, name, env):
    text = BARS[int(name.split("@")[1].split("_")[0])]
    c.column((32, 1, 112, 15), 14)
    c.game_text(env.fonts["small"], text, 34, 3, (0, 0, 0))


class Env:
    """What the recipes share."""

    def __init__(self):
        self.fs = art.original()
        self.fonts = gfx.fonts(self.fs)

    def jp(self, name):
        return art.Picture(self.fs, name).rgba()


def main():
    import logos  # noqa: F401  its recipes

    env = Env()
    want = sys.argv[1:] or ["*"]
    names = [n for n in RECIPES if any(fnmatch.fnmatch(n, w) for w in want)]
    if not names:
        raise SystemExit("no such picture")
    for name in names:
        c = Canvas(env.jp(name))
        RECIPES[name](c, name, env)
        art.save(art.WORK / "jp" / f"{name}.png", c.jp)
        art.save(art.WORK / "en" / f"{name}.png", c.px)
    sys.argv = ["art.py", "import", *names]
    art.main()


if __name__ == "__main__":
    sys.modules["letter"] = sys.modules["__main__"]
    main()
