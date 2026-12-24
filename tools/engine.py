"""engine.py: the code changes of the translation (docs/re/engine.md). tools/build.py calls install().

- Dialogue advances by the width of each letter (the fonts themselves: tools/nftr.py).
- Name plates draw half-width names, in the plate's own lettering, or one of two narrower ones when the name is too long.
- A string too long for its place in the game's data goes to a pool; a 3-byte token stands in for it (Pool).

asm/hooks.s, its tables and the pool form one block. The ARM9 start-up code copies it to the bottom of the heap (a third
autoload block), and the heap starts after it. Every patched word is checked against the original first."""
import struct
from pathlib import Path

from keystone import KS_ARCH_ARM, KS_MODE_ARM, Ks

import nftr

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / "asm" / "hooks.s"
RAM = 0x02000000
PARAMS = 0xB64  # module parameters: autoload list start, list end, autoload data start, ...
HEAP_LITERAL, HEAP = 0x02005CF8, 0x020D93E0  # the word that says where the heap starts, and its value
CODE_ROOM = 0x500
TOKEN = 2  # a byte no string of the game holds
STRIP_W = 160  # ten sprites of 16 pixels
LINE_ROOM = 512
BLOCK_MAX = 0x10000

# Pixels of a name plate before its frame ends or the next row's sprites begin, by the address its call returns to. A name
# past it is drawn in narrower lettering. Rows of the four lists have 6 sprites, the other plates 10. INDENT: the name starts three
# pixels further right, off the number or the edge of the screen before it, where the Japanese letters have a margin of their own.
SPEAKER = 0x020258A4  # inside 020257ac, which only the dialogue box uses
INDENT = 3 << 16
LIST = INDENT | 84
PLATES = {SPEAKER: 86, 0x0204FA98: LIST, 0x0208E064: LIST, 0x0209A8FC: LIST, 0x020B2F34: LIST,  # lists: party, contest
          0x02085684: 100, 0x02086978: 100, 0x02086B5C: 100, 0x0208774C: 100, 0x02087EAC: 100,  # contest scores
          0x0209DAB4: 84, 0x0209DC90: 84,  # unit data: the job's icon has the tiles of the seventh sprite
          0x0209F5A8: INDENT | 118, 0x0209FFD0: INDENT | 118,  # team name
          0x02049688: 140, 0x0204A8F4: 140, 0x0204AAC8: 140, 0x0204AC7C: 140,  # name entry
          0: 100}  # the status screen, whose slanted edge cuts in at 142, and the rest

# hook number in the entry table of hooks.s
TYPED, SKIP, BOX, DRAW, PLATE, FILL, WIDEN, NARROW = range(8)
# (address, original instruction, new one); {n} is the address of hook n
SITES = [
    # 02054660, dialogue typed letter by letter: x = 56 + pen
    (0x02054818, "mul lr, r12, r2", "mov lr, r12"),
    (0x02054850, "add r1, r1, #2", "add r1, r1, #12"),
    (0x02054898, "mul r2, r12, r2", "mov r2, r12"),
    (0x020548C4, "add r1, r1, #1", "bl {%d}" % TYPED),
    # 02055684, the same box drawn at once
    (0x02055780, "mla r8, r6, r0, r8", "add r8, r8, r6"),
    (0x02055994, "mla r2, r6, r2, r8", "add r2, r8, r6"),
    (0x020559B0, "add r6, r6, #2", "add r6, r6, #12"),
    (0x020559D8, "mla r2, r6, r2, r8", "add r2, r8, r6"),
    (0x020559F4, "add r6, r6, #1", "bl {%d}" % SKIP),
    # 02051a34, the third typed box
    (0x02051B3C, "mul r2, r3, r2", "mov r2, r3"),
    (0x02051B64, "add r1, r1, #2", "add r1, r1, #12"),
    (0x02051BAC, "mul r2, lr, r12", "mov r2, lr"),
    (0x02051BD0, "add r1, r1, #1", "bl {%d}" % BOX),
    # NNS text canvas, draw string
    (0x02037BC0, "push {r4, r5, r6, r7, r8, lr}", "b {%d}" % DRAW),
    # 020258ac, name plate
    (0x0202595C, "bl #0x20169e0", "bl {%d}" % PLATE),
    (0x02025BC0, "b #0x20259f0", "b {%d}" % FILL),
    # name entry: team name in, hero's name in (and its length), either one out
    (0x02048C90, "bl #0x20047f0", "bl {%d}" % WIDEN),
    (0x02048D68, "bl #0x20047f0", "bl {%d}" % WIDEN),
    (0x02048D48, "mov r0, #6", "mov r0, #8"),
    (0x0204B1A4, "bl #0x20047f0", "bl {%d}" % NARROW),
    # status screen, top right: the costume's icon and its name (common/Subcommon 117-) start 12 pixels further left
    (0x02042388, "mov r1, #0xb2", "mov r1, #0xa6"),
    (0x02042524, "mov r1, #0xb2", "mov r1, #0xa6"),
]
OV2_SITES = [
    # the same header on the contest's status screen
    (0x0208CBAC, "mov r1, #0xb2", "mov r1, #0xa6"),
    (0x0208D334, "mov r1, #0xb2", "mov r1, #0xa6"),
    # the party screen's menu: the unused animations 313 and 315 (r4 is 1), whose box gfx.WIDER makes wider, in place of 310 and
    # 312, which the keyboard's box has too
    (0x020A150C, "ldr r1, [pc, #0x134]", "add r1, r4, #0x138"),
    (0x020A1514, "moveq r1, #0x138", "addeq r1, r1, #2"),
    # its Sort menu: when it is made (r5 is 212), when it opens again
    (0x020A504C, "add r1, r5, #0x62", "add r1, r5, #0x65"),
    (0x020A6C48, "moveq r1, #0x138", "addeq r1, r1, #2"),
    (0x020A6DB0, ".word 0x136", ".word 0x139"),
]
OV2 = 0x02084380
HERO_LETTERS, TEAM_LETTERS = 8, 10

# The name-entry keys: 8 pages of 66 (6 rows of 11), 7 bytes each. Tab かな shows pages 0-2, カナ 3-5, 英数 6 and 7. The
# keyboards themselves are pictures (docs/re/graphics.md, bg/hiragana, katakana, eisuu_large, eisuu_small): same layout.
KEYS, KEY, BLANK, SPACE = 0x0205C858, 7, "　", "空白"
SIGNS = ["0123456789", "!?+-     " + SPACE[0]]  # the last key of the last row is the space key
PAGES = [["ABCDEFGHIJ", "KLMNOPQRST", "UVWXYZ", ""] + SIGNS] * 3 + \
        [["abcdefghij", "klmnopqrst", "uvwxyz", ""] + SIGNS] * 3 + \
        [["0123456789", "!?+-", "", "", "", "         " + SPACE[0]]] * 2


def wide(c):
    """The full-width form of an ASCII character the editor has a plate picture for, else None."""
    if c.isalnum() or c in "!?+":
        return chr(ord(c) + 0xFEE0)
    return {" ": BLANK, "-": "－"}.get(c)


def keys():
    """The key table for KEYS."""
    out = b""
    for page in PAGES:
        for row in page:
            for c in row.ljust(11):
                out += (SPACE if c == SPACE[0] else wide(c)).encode("cp932").ljust(KEY, bytes(1))
    return out


def asm(text, addr):
    code, _ = Ks(KS_ARCH_ARM, KS_MODE_ARM).asm(text, addr)
    return bytes(code)


class Pool:
    """Long strings. token(text) gives the bytes to store in place of the text."""

    def __init__(self):
        self.ids = {}

    def token(self, text):
        n = self.ids.setdefault(text, len(self.ids))
        if n >= 94 * 94:
            raise ValueError("the string pool is full")
        return bytes((TOKEN, 0x21 + n // 94, 0x21 + n % 94))

    def table(self, at):
        """The address table and the strings, for address `at`."""
        raws = [t.encode("cp932") + b"\0" for t in self.ids]
        offs, o = [], at + 4 * len(raws)
        for t, r in zip(self.ids, raws):
            if len(r) > LINE_ROOM // 2:
                raise ValueError(f"{len(r)} bytes is too long for the string pool: {t}")
            offs.append(o)
            o += len(r)
        return b"".join(struct.pack("<I", x) for x in offs) + b"".join(raws)


def plate_picture(d):
    """16 rows of 16 colour numbers of a plate letter, gra/font/name/fontXXXX.NCGR."""
    raw = d[d.index(b"RAHC") + 0x20:][:128]
    px = [[0] * 16 for _ in range(16)]
    for i, b in enumerate(raw):
        t, y, x = i // 32, i % 32 // 4, i % 4 * 2
        for k, v in enumerate((b & 15, b >> 4)):
            px[t // 2 * 8 + y][t % 2 * 8 + x + k] = v
    return px


COLOURS = bytes((0, 2, 10, 5))  # of the plate palette: none, outline, blend, ink


def outlined(rows):
    """16 rows of 0, 1 (outline), 3 (ink) from an ink drawing, one pixel wider on both sides."""
    w = max(map(len, rows))
    ink = {(x + 1, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "#"}
    near = {(x + i, y + j) for x, y in ink for i in (-1, 0, 1) for j in (-1, 0, 1)}
    return [[3 if (x, y) in ink else 1 if (x, y) in near else 0 for x in range(w + 2)] for y in range(16)]


def cut(px):
    """px without empty columns at its sides."""
    used = [x for x in range(len(px[0])) if any(r[x] for r in px)]
    return [r[used[0]:used[-1] + 1] for r in px]


def plate_table(glyphs, space):
    """The lettering as hooks.s reads it: 95 words (advance, width, offset), then 16 words of 2-bit pixels a glyph.
    Letters share their outline, so each advances one pixel less than its width."""
    head, body = [], b""
    for c in range(0x20, 0x7F):
        px = glyphs.get(chr(c))
        if not px:
            head.append((space << 24) if c == 0x20 else 0)
            continue
        w = len(px[0])
        head.append((w - 1) << 24 | w << 16 | 95 * 4 + len(body))
        body += b"".join(struct.pack("<I", sum(v << 2 * x for x, v in enumerate(r))) for r in px)
    return struct.pack("<95I", *head) + body


def plate_letters(fs):
    """(big, bold, small) glyph pictures by character: the game's own plate letters, Font12 with thick strokes and an outline,
    Font12 with an outline."""
    lower = {n.lower(): n for n in fs}
    back = {v: i for i, v in enumerate(COLOURS)}
    big = {}
    for c in range(0x21, 0x7F):
        code = "－" if c == 0x2D else chr(c + 0xFEE0)
        name = lower.get(f"gra/font/name/font{code.encode('cp932').hex()}.ncgr")
        if name:
            big[chr(c)] = cut([[back[v] for v in r] for r in plate_picture(fs[name])])
    for c, rows in nftr.art(nftr.ART)["plate"].items():
        big[c] = cut(outlined(rows))
    font = nftr.Font(nftr.english(fs["font/Font12.NFTR"], 12))
    small = {chr(c): cut(outlined(["."] * 4 + font.rows(c))) for c in range(0x21, 0x7F)}
    bold = {chr(c): cut(outlined(["."] * 4 + nftr.thick(font.rows(c)))) for c in range(0x21, 0x7F)}
    for px in (*small.values(), *bold.values()):
        del px[16:]
    return big, bold, small


def block(fs, pool):
    """(bytes of the block at HEAP, size of the zeroed buffers after it, addresses of the hooks)."""
    big, bold, small = plate_letters(fs)
    parts, at = {}, HEAP + CODE_ROOM
    tables = [("WIDTHS", nftr.advances(nftr.english(fs["font/Font12.NFTR"], 12))), ("COLOURS", COLOURS),
              ("BIG", plate_table(big, 5)), ("BOLD", plate_table(bold, 4)), ("SMALL", plate_table(small, 4)),
              ("LIMITS", b"".join(struct.pack("<2I", k, v) for k, v in PLATES.items())),
              ("WIDE", b"".join((wide(chr(c)) or BLANK).encode("cp932") for c in range(0x20, 0x7F)))]
    data = b""
    for name, raw in tables:
        parts[name] = at + len(data)
        data += raw + bytes(-len(raw) % 4)
    parts["POOL"] = at + len(data)
    data += pool.table(parts["POOL"])
    data += bytes(-(CODE_ROOM + len(data)) % 32)
    free = parts["LINE"] = at + len(data)
    parts["PITCH"] = free + LINE_ROOM
    parts["STRIP"] = free + LINE_ROOM + 32
    bss = LINE_ROOM + 32 + STRIP_W * 16
    source = "\n".join(line.split(";")[0] for line in HOOKS.read_text(encoding="utf-8").splitlines())
    text = source.format(
        TOKEN=TOKEN, STRIP_W=STRIP_W, STRIP_WORDS=STRIP_W * 4, SPEAKER=SPEAKER, DRAW_BODY="#0x02037bc4",
        STRNCPY="#0x020169e0", STRCPY="#0x020169ac", FLUSH="#0x02005914", PLATE_NEXT="#0x020259f0", **{k: hex(v) for k, v in parts.items()})
    code = asm(text, HEAP)
    if len(code) > CODE_ROOM:
        raise ValueError(f"hooks take {len(code):#x} bytes, CODE_ROOM is {CODE_ROOM:#x}")
    out = code.ljust(CODE_ROOM, b"\0") + data
    if len(out) + bss > BLOCK_MAX:
        raise ValueError(f"the block takes {len(out) + bss:#x} bytes of heap, at most {BLOCK_MAX:#x} (docs/re/engine.md)")
    return out, bss, {str(i): HEAP + 4 * i for i in range(NARROW + 1)}


def patched(code, base, sites, hooks=()):
    """A module (decompressed, loaded at `base`) with the instructions of `sites` replaced."""
    d = bytearray(code)
    for addr, old, new in sites:
        at = addr - base
        if d[at:at + 4] != asm(old, addr):
            raise ValueError(f"{addr:08x}: expected {old}, found {d[at:at + 4].hex()}")
        for k, v in dict(hooks).items():
            new = new.replace("{%s}" % k, f"#{v:#x}")
        d[at:at + 4] = asm(new, addr)
    return d


def install(arm9, fs, pool):
    """The ARM9 module (decompressed) with the patches and the block."""
    data, bss, hooks = block(fs, pool)
    d = patched(arm9, RAM, SITES, hooks)
    table = keys()
    d[KEYS - RAM:KEYS - RAM + len(table)] = table
    first, last, _ = struct.unpack_from("<3I", d, PARAMS)
    if last - RAM != len(d) or struct.unpack_from("<I", d, HEAP_LITERAL - RAM)[0] != HEAP:
        raise ValueError("not the original ARM9 layout")
    struct.pack_into("<I", d, HEAP_LITERAL - RAM, HEAP + len(data) + bss)
    blocks = d[first - RAM:] + struct.pack("<3I", HEAP, len(data), bss)
    struct.pack_into("<2I", d, PARAMS, first + len(data), first + len(data) + len(blocks))
    return bytes(d[:first - RAM] + data + blocks)
