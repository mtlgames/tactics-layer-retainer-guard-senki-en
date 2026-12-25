"""logos.py: the recipes of tools/letter.py for the title logo and the 21 contests: board = the logo (160x112), strip = its banner in
the contest list (128x32). Names as in the contest list (glossary.md)."""
from letter import recipe

WHITE, BLACK = (255, 255, 255), (16, 16, 16)


def board(n):
    return recipe(f"contest/ContestBoard{n:03}@1")


def strip(n):
    return recipe(f"contest/ContestName{n:03}@0")


@recipe("bg/LogoTitle")
def title(c, name, env):
    c.heal((15, 77, 85, 87), near=[(74, 148, 214, 110)])
    c.heal((66, 118, 184, 136), near=[(66, 74, 148, 130)])
    c.text("TACTICS LAYER", 50, 82, 6, w=64, font="round", fill=(74, 165, 239), strokes=[(1.2, (90, 41, 33))])
    c.text("Litina Guard Senki", 124, 127, 9, w=112, fill=(57, 49, 123), strokes=[(1.3, (255, 239, 247))])


# 1 Miss Hirasaka 2-B: chalk on the blackboard
CHALK = [(206, 247, 255), (90, 181, 247)]
SLATE = (24, 74, 74)


@board(1)
def _(c, name, env):
    c.clear([(0, 8), (90, 8), (90, 24), (76, 25), (0, 33)])
    # down to the ledge, around the books on it
    c.fill(SLATE, [(4, 35), (40, 29), (90, 26), (91, 37), (152, 37), (150, 78), (148, 88), (135, 87), (120, 85), (105, 83), (99, 83),
                   (99, 77), (82, 77), (82, 83), (70, 83), (55, 83), (40, 85), (25, 87), (13, 89), (10, 75)])
    c.line((99, 107, 115), [(2, 34), (40, 28), (90, 25)])
    c.line((181, 198, 198), [(2, 35), (40, 29), (90, 26)])
    c.column((108, 82, 120, 88), 122)  # ends of strokes on the ledge and at the frame
    c.fill(SLATE, (149, 76, 151, 84))
    c.text("Class 2-B", 46, 37, 11, w=66, font="wave", fill=CHALK, strokes=[(1, (49, 115, 189))], turn=6)
    c.text("Miss Hirasaka", 80, 62, 22, w=134, font="wave", fill=CHALK, strokes=[(2.2, WHITE), (1.2, (66, 140, 214))], turn=2)


@strip(1)
def _(c, name, env):
    c.fill(SLATE, (4, 2, 81, 28))
    c.column((10, 28, 81, 31), 97)
    c.text("Class 2-B", 28, 8, 7, w=44, font="wave", fill=CHALK[1])
    c.text("Miss Hirasaka", 45, 20, 10, w=80, font="wave", fill=CHALK[0])


# 2 Onee-sama Battle
GOLD, BROWN = [(255, 247, 148), (239, 206, 66)], (140, 49, 33)


@board(2)
def _(c, name, env):
    c.clear((129, 50, 159, 76), (9, 74, 15, 82))  # with the ribbon's end, which hung on the last letter
    c.heal((14, 36, 76, 56), (12, 54, 140, 96))
    c.text("Onee-sama", 56, 49, 15, w=94, font="wave", fill=GOLD, strokes=[(2, BROWN)], turn=3)
    c.text("Battle", 78, 77, 29, w=112, font="wave", fill=GOLD, strokes=[(2.5, BROWN)], turn=4)


@strip(2)
def _(c, name, env):
    c.heal((8, 1, 75, 30), solid=True)
    c.text("Onee-sama", 40, 8, 9, w=62, font="wave", fill=GOLD, strokes=[(1.2, BROWN)])
    c.text("Battle", 42, 22, 11, w=62, font="wave", fill=GOLD, strokes=[(1.2, BROWN)])


# 3 Curvy VS Slim: the VS stays
FIRE, DEEP, DUSK = [(198, 49, 33), (255, 140, 82)], [(49, 74, 206), (165, 173, 239)], (66, 41, 74)


@board(3)
def _(c, name, env):
    # what stood behind the old letters: two figures in blue and cream, a gold stick across them
    gone = c.mask((2, 58, 35, 71), [(4, 32), (56, 32), (56, 39), (83, 39), (83, 49), (110, 48), (111, 60), (90, 69), (36, 69), (4, 58)],
                  [(70, 67), (100, 57), (110, 57), (112, 61), (144, 62), (144, 101), (68, 101)])
    keep, blue, cream, plum = c.px.copy(), (123, 222, 214), (255, 246, 180), (82, 41, 74)
    c.px[gone] = 0
    c.fill(blue, [(13, 31), (74, 31), (62, 43), (58, 52), (88, 52), (93, 48), (122, 48), (124, 62), (127, 72), (129, 80), (129, 90),
                  (127, 97), (121, 102), (46, 101), (30, 58)])
    c.fill(cream, [(36, 50), (56, 50), (64, 68), (44, 69)],
           [(104, 48), (119, 46), (120, 60), (123, 72), (125, 82), (122, 94), (112, 101), (96, 101), (92, 92), (93, 82), (97, 63)])
    c.line(plum, [(62, 38), (57, 53)])
    c.line(plum, [(80, 38), (92, 50)])
    c.line(plum, [(122, 58), (124, 64), (127, 72), (129, 80), (129, 90), (127, 97), (121, 102)])
    c.clear([(81, 103), (84, 99), (88, 103)])  # where the two meet at the bottom
    c.line(plum, [(79, 102), (84, 98), (89, 102)])
    c.fill(blue, [(11, 31), (16, 31), (18, 42), (13, 38)])
    c.line(plum, [(10, 31), (11, 36), (15, 44), (30, 58), (37, 70)])
    c.line(plum, [(108, 45), (56, 74)], 5)
    c.line((239, 181, 66), [(108, 45), (56, 74)], 3)
    c.line((255, 230, 90), [(107, 45), (56, 73)])
    c.px[~gone] = keep[~gone]
    c.text("Curvy", 54, 47, 22, w=94, font="wave", fill=FIRE, strokes=[(3, DUSK), (1.8, WHITE)], turn=3)
    c.text("Slim", 106, 82, 23, w=66, font="wave", fill=DEEP, strokes=[(3, DUSK), (1.8, WHITE)], turn=3)


@strip(3)
def _(c, name, env):
    c.heal((2, 1, 56, 17), (2, 15, 21, 25), (38, 15, 70, 31), solid=True)
    c.text("Curvy", 29, 8, 10, w=46, font="wave", fill=FIRE, strokes=[(1.2, WHITE)])
    c.text("Slim", 53, 22, 11, w=28, font="wave", fill=DEEP[0], strokes=[(1.2, WHITE)])


# 4 Shrine Maiden Contest
@board(4)
def _(c, name, env):
    c.heal((61, 24, 81, 102), (78, 14, 103, 57))
    for k, word in enumerate(("Shrine", "Maiden", "Contest")):
        c.text(word, 80, 33 + 23 * k, 15, w=(82, 86, 96)[k], font="east", fill=BLACK, strokes=[(1.8, WHITE)])


@strip(4)
def _(c, name, env):
    c.heal((8, 4, 124, 28), solid=True)
    c.text("Shrine Maiden", 64, 10, 9, w=108, font="east", fill=BLACK, strokes=[(1.2, WHITE)])
    c.text("Contest", 64, 23, 9, w=62, font="east", fill=BLACK, strokes=[(1.2, WHITE)])


# 5-8 the four Breezes
def breeze(n, word, fill, rim, edge, width, right=142, left=12, thing=None, sky=None, end=77):
    """thing: right and upper edge of what stands before the lettering at the lower left. sky: the colour behind the lettering at the
    right, where a tree trunk would darken it. end: right end of the lettering on the strip."""
    x, y = thing or (left + 24, 84)

    @board(n)
    def _(c, name, env):
        trunk = c.px[40:92, right:right + 10].copy()
        if sky:
            c.fill(sky, (right, 40, right + 9, 91))
            c.clear((9, 67, 15, 73))  # the end of a stroke
        c.heal([(12, 24), (right - 16, 24), (right, 46), (right, 84), (right - 16, 90), (x, 90), (x, y), (left, y)])
        c.px[40:92, right:right + 10] = trunk
        if sky:
            c.column((right - 16, 28, right, 60), right - 17)  # the twigs darken it too
        c.text(word, 66, 45, 23, w=width, font="wave", fill=fill, strokes=[(3, edge), (2, rim)], turn=3)
        c.text("Breeze", 97 if thing else 82, 74, 23, w=84 if thing else 92, font="wave", fill=fill, strokes=[(3, edge), (2, rim)], turn=3)

    @strip(n)
    def _(c, name, env):
        c.heal((left - 6, 1, left + 3, 31), near=[(*k, 60) for k in (*fill, edge)], solid=True)  # ends of strokes
        c.heal((left + 2, 1, end, 31), solid=True)
        c.text(word, 44, 9, 10, w=min(58, width * 0.62), font="wave", fill=fill, strokes=[(1.4, rim)])
        c.text("Breeze", 49, 22, 10, w=56, font="wave", fill=fill, strokes=[(1.4, rim)])


breeze(5, "Spring", [(222, 33, 66), (255, 132, 156)], WHITE, (206, 41, 74), 90, right=132, sky=(255, 190, 198))
breeze(6, "Summer", [(239, 107, 0), (247, 165, 66)], (255, 239, 206), (140, 66, 33), 102, thing=(54, 77))
breeze(7, "Autumn", [(181, 33, 33), (247, 140, 74)], (255, 231, 206), (115, 33, 33), 102, left=16, thing=(48, 76), end=83)
breeze(8, "Winter", [(115, 90, 148), (239, 99, 115)], WHITE, (82, 57, 99), 90, left=16, thing=(44, 61))


# 9 No. 1 Moe Girl: the NO.1 stays
@board(9)
def _(c, name, env):
    c.heal([(4, 30), (104, 30), (104, 62), (98, 71), (4, 71)])
    c.text("Moe Girl", 54, 52, 22, w=94, font="wave", fill=[(231, 99, 33), (255, 189, 82)],
           strokes=[(3, (173, 41, 49)), (2, (255, 222, 206))], turn=3)


@strip(9)
def _(c, name, env):
    c.heal((9, 1, 63, 17), solid=True)
    c.text("Moe Girl", 37, 9, 10, w=50, font="wave", fill=[(231, 99, 33), (247, 165, 66)], strokes=[(1.3, (255, 239, 222))])


# 10 Cool Grand Prix: the COOL and its wing stay
AQUA = [(16, 173, 206), (33, 222, 206)]


@board(10)
def _(c, name, env):
    c.clear((112, 38, 127, 46), [(24, 61), (60, 58), (92, 57), (104, 46), (113, 42), (126, 42), (126, 58), (118, 72), (100, 84), (60, 89), (36, 88), (25, 78)])
    c.text("Grand Prix", 75, 71, 16, w=88, font="wave", fill=AQUA, strokes=[(3, (16, 82, 107)), (2, WHITE)], turn=12)


@strip(10)
def _(c, name, env):
    c.heal([(20, 19), (56, 14), (58, 24), (52, 28), (22, 29)], solid=True)
    c.text("Grand Prix", 39, 22, 7, w=40, font="wave", fill=(8, 107, 148), strokes=[(1, WHITE)], turn=5)


# 11 Gorgeous Show: lamps on a sign
@board(11)
def _(c, name, env):
    c.fill((24, 20, 16), (19, 43, 141, 71))
    c.text("Gorgeous Show", 80, 56, 13, w=116, font="pixel", fill=(231, 156, 33), sharp=True)


@strip(11)
def _(c, name, env):
    c.fill((41, 33, 24), (10, 7, 79, 24))
    c.text("Gorgeous Show", 44, 15, 10, w=64, font="narrow", fill=(222, 156, 33))


# 12 Charm Queen
PLUM, SPARK = [(156, 49, 156), (57, 16, 74)], (255, 231, 247)


@board(12)
def _(c, name, env):
    c.heal([(62, 14), (82, 12), (110, 26), (110, 56), (74, 58), (62, 40)], (68, 60, 120, 94))
    c.text("Charm", 82, 38, 22, w=74, font="brush", fill=PLUM, strokes=[(2, SPARK)], turn=5)
    c.text("Queen", 90, 74, 21, w=70, font="brush", fill=PLUM, strokes=[(2, SPARK)], turn=5)


@strip(12)
def _(c, name, env):
    c.heal((8, 1, 60, 31), solid=True)
    c.text("Charm", 33, 10, 11, w=44, font="brush", fill=(82, 16, 99), strokes=[(1.4, SPARK)])
    c.text("Queen", 42, 23, 10, w=44, font="brush", fill=(82, 16, 99), strokes=[(1.4, SPARK)])


# 13 Miss Don Quixote: a black band where the black-edged letters were
@board(13)
def _(c, name, env):
    c.fill((0, 0, 0), (18, 39, 139, 80))
    c.text("Miss Don Quixote", 78.5, 59, 27, w=112, font="narrow", fill=WHITE)


@strip(13)
def _(c, name, env):
    c.fill((0, 0, 0), (3, 4, 78, 28))
    c.text("Miss Don Quixote", 41, 16, 15, w=74, font="narrow", fill=WHITE)


# 14 Miss Gamerssu
ORANGE = (247, 132, 66)


@board(14)
def _(c, name, env):
    c.disc(ORANGE, 29.5, 54.5, 21)
    c.clear((104, 28, 142, 41), (104, 82, 142, 84))
    c.column((57, 41, 144, 82), 56)
    c.text("Miss", 30, 55, 14, w=31, font="wave", fill=WHITE, strokes=[(1.8, BLACK)], turn=6)
    c.text("Gamerssu", 100, 59, 18, w=80, font="wave", fill=WHITE, strokes=[(1.8, BLACK)])


@strip(14)
def _(c, name, env):
    c.column((47, 1, 111, 31), 112)
    c.disc((247, 115, 49), 27, 15.5, 16.6)
    c.px[[0, -1]] = c.jp[[0, -1]]  # the frame
    c.text("Miss", 27, 16, 10, w=23, font="wave", fill=WHITE, strokes=[(1.2, BLACK)], turn=6)
    c.text("Gamerssu", 80, 15, 12, w=58, font="wave", fill=WHITE, strokes=[(1.2, BLACK)])


# 15 Yamato Nadeshiko
NAVY = (24, 24, 74)


@board(15)
def _(c, name, env):
    c.heal((65, 0, 91, 112))
    c.text("Yamato", 80, 42, 18, w=88, font="east", fill=NAVY, strokes=[(2, WHITE)])
    c.text("Nadeshiko", 80, 70, 18, w=112, font="east", fill=NAVY, strokes=[(2, WHITE)])


@strip(15)
def _(c, name, env):
    c.column((4, 1, 24, 31), 3)  # the sky, a colour a row, on both sides of the picture
    c.column((107, 1, 125, 31), 125)
    old = c.px.copy()
    c.heal((24, 4, 107, 29), near=[(*NAVY, 110), (99, 107, 140, 70), (255, 255, 255, 30)], solid=True)
    gone = (c.px != old).any(2)
    # the round window behind the letters: paper screen and dark wood above their rail, cream wall, trunk and water below it
    c.fill((247, 247, 255), (28, 1, 74, 15))
    for x in (40, 48, 56, 62, 68):
        c.line((189, 164, 164), [(x, 1), (x, 14)])
    c.line((189, 164, 164), [(28, 9), (73, 9)])
    c.fill((132, 180, 230), [(48, 1), (54, 1), (62, 14), (54, 14)])
    c.fill((115, 57, 57), (73, 1, 103, 19))
    c.fill((255, 238, 222), (28, 18, 70, 31))
    c.fill((148, 115, 90), [(66, 18), (79, 18), (83, 31), (71, 31)])
    c.fill((181, 239, 231), [(79, 18), (103, 18), (103, 31), (83, 31)])
    c.fill((90, 41, 41), (28, 14, 80, 18))
    c.fill((98, 57, 49), (25, 1, 30, 31))
    c.fill((197, 123, 106), (102, 1, 106, 31))
    c.px[~gone] = old[~gone]
    for x in (24, 106):
        c.line((66, 57, 90), [(x, 1), (x, 30)])
    c.text("Yamato", 64, 9, 10, w=62, font="east", fill=NAVY, strokes=[(1.3, WHITE)])
    c.text("Nadeshiko", 64, 23, 10, w=86, font="east", fill=NAVY, strokes=[(1.3, WHITE)])


# 16 Miss My Waifu
INK = (33, 33, 49)


@board(16)
def _(c, name, env):
    c.fill(WHITE, [(15, 43), (39, 37), (43, 58), (21, 64)])
    c.clear((46, 38, 134, 90))
    c.line(INK, [(42, 36), (45, 44), (46, 61)])
    c.text("Miss", 29, 50, 11, w=23, font="wave", fill=INK, turn=10)
    c.text("My Waifu.", 93, 62, 23, w=80, font="wave", fill=INK, strokes=[(4, INK), (2.5, WHITE)])


@strip(16)
def _(c, name, env):
    c.fill(WHITE, (22, 6, 39, 18), (43, 3, 100, 31))
    c.text("Miss", 31, 12, 8, w=17, font="wave", fill=INK, turn=6)
    c.text("My Waifu.", 78, 16, 13, w=66, font="wave", fill=INK)


# 17 a plate over the old lettering: nothing of the drawing under it is redrawn
PINK = (214, 49, 66)


def plate(c, x0, y0, x1, y1):
    c.fill(PINK, [(x0 + 2, y0), (x1 - 3, y0), (x1 - 1, y0 + 2), (x1 - 1, y1 - 3), (x1 - 3, y1 - 1), (x0 + 2, y1 - 1), (x0, y1 - 3), (x0, y0 + 2)])
    c.fill((255, 247, 239), (x0 + 2, y0 + 2, x1 - 2, y1 - 2))


@board(17)
def _(c, name, env):
    plate(c, 9, 44, 151, 99)
    c.text("Miss", 80, 55, 11, w=36, font="wave", fill=PINK)
    c.text("Big Boobs", 80, 79, 21, w=126, font="wave", fill=BLACK)


@strip(17)
def _(c, name, env):
    plate(c, 10, 1, 118, 31)
    c.text("Miss", 28, 16, 9, w=26, font="wave", fill=PINK)
    c.text("Big Boobs", 79, 16, 12, w=70, font="wave", fill=BLACK)


# 18 Miss Man's Dream
BLOOD, SAND = [(82, 24, 16), (206, 24, 16)], (239, 206, 165)


@board(18)
def _(c, name, env):
    c.clear([(34, 14), (86, 14), (86, 44), (128, 46), (128, 72), (34, 72)])
    sun = c.mask((0, 0, 160, 71))
    keep = c.px.copy()
    for y in range(6, 71):  # yellow above, orange at the horizon
        t = max(0, y - 34) / 36
        colour = [round(a + (b - a) * t) for a, b in ((255, 222), (222, 99), (16, 16))]
        half = max(0, 35 ** 2 - (y - 41) ** 2) ** 0.5
        c.px[y, round(78 - half):round(78 + half) + 1] = (*colour, 255)
    c.px[sun & (keep[:, :, 3] > 0)] = keep[sun & (keep[:, :, 3] > 0)]
    c.heal((34, 72, 128, 92))
    c.text("Man's", 66, 40, 23, w=76, font="brush", fill=BLOOD, strokes=[(2.4, (66, 16, 16)), (1.4, SAND)], turn=4)
    c.text("Dream", 82, 71, 24, w=92, font="brush", fill=BLOOD, strokes=[(2.4, (66, 16, 16)), (1.4, SAND)], turn=4)


@strip(18)
def _(c, name, env):
    c.column((3, 1, 84, 31), 2)
    c.heal((78, 1, 104, 31), solid=True)
    c.text("Man's Dream", 55, 17, 15, w=92, font="brush", fill=BLOOD, strokes=[(1.4, SAND)], turn=2)


# 19 EDF Entry Exam
STEEL = [(255, 255, 255), (148, 148, 156), (231, 231, 239)]


@board(19)
def _(c, name, env):
    c.heal((15, 58, 146, 86))
    c.text("EDF Entry Exam", 80, 72, 20, w=126, font="narrow", fill=STEEL, strokes=[(1.6, (41, 41, 49))])


@strip(19)
def _(c, name, env):
    c.column((3, 1, 84, 31), 2)
    c.text("EDF Entry Exam", 44, 16, 15, w=76, font="narrow", fill=WHITE, strokes=[(1.3, (41, 41, 49))])


# 20 Chanbara Class
RUST = [(99, 8, 8), (156, 24, 24)]


@board(20)
def _(c, name, env):
    c.heal([(28, 34), (98, 28), (100, 54), (28, 64)], [(58, 56), (124, 52), (124, 98), (60, 92)])
    c.text("Chanbara", 72, 47, 21, w=96, font="brush", fill=RUST, strokes=[(1.8, WHITE)], turn=4)
    c.text("Class", 92, 75, 22, w=62, font="brush", fill=RUST, strokes=[(1.8, WHITE)], turn=4)


@strip(20)
def _(c, name, env):
    c.heal((3, 1, 120, 31), solid=True)
    c.text("Chanbara Class", 62, 16, 15, w=112, font="brush", fill=RUST, strokes=[(1.4, WHITE)], turn=2)


# 21 Idol Entry Exam
ROSE, WINE = [(255, 222, 231), (239, 57, 132)], (99, 33, 57)


@board(21)
def _(c, name, env):
    c.heal((13, 47, 159, 78))
    c.text("Idol Entry Exam", 86, 63, 17, w=136, fill=ROSE, strokes=[(3, WINE), (1.4, WHITE)])


@strip(21)
def _(c, name, env):
    # paper with staff lines, the rainbow (a colour a column) from yellow on the left, its outline
    yellow, edge = (255, 214, 0), (74, 66, 107)
    rainbow = c.px[3, 50:117].copy()
    c.column((5, 4, 40, 24), 4)
    c.column((116, 6, 125, 24), 125)
    c.fill(yellow, [(38, 1), (36, 8), (30, 12), (14, 15), (6, 21), (5, 25), (52, 25), (52, 4), (44, 4)])
    c.px[4:24, 50:117] = rainbow
    c.fill((0, 123, 255), (115, 6, 119, 24))
    c.line(edge, [(37, 2), (35, 8), (29, 12), (14, 15), (7, 20), (4, 24)])
    c.line(edge, [(118, 5), (120, 12), (119, 23)])
    c.text("Idol Entry Exam", 64, 16, 11, w=106, fill=ROSE, strokes=[(1.6, WINE)])
