"""tables.py: where the text sits in data/*.dat and scenario/*.dat (see docs/re/text.md, docs/re/tables.md).

Used by the recon check now and by the extractor later. Offsets are per record; every width is in bytes."""
import re
import struct

# file -> (record size, {field: (offset, bytes, lines)}); a field with n lines is n fixed fields back to back.
TABLES = {
    "data/weapondata.dat": (0xA4, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/protectordata.dat": (0xA2, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/itemdata.dat": (0x9B, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/skilldata.dat": (0xAC, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/clothdata.dat": (0x98, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/freemapdata.dat": (0x8A, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3)}),
    "data/objectdata.dat": (0x1A, {"name": (0x00, 16, 1)}),
    "data/posdata.dat": (0x67, {"desc": (0x00, 40, 2)}),
    "data/contestdata.dat": (0xFC, {"name": (0x00, 16, 1), "desc": (0x10, 40, 3), "intro": (0x96, 32, 3)}),
    "data/contestcharadata.dat": (0x20, {"name": (0x00, 12, 1)}),
    "data/questiondata.dat": (0xAE, {"question": (0x00, 32, 3), "answer1": (0x60, 24, 1), "answer2": (0x7A, 24, 1),
                                     "answer3": (0x94, 24, 1)}),
    "data/judge.dat": (0xD2, {"lines": (0x02, 32, 6)}),
    "data/Playdata_Chara.dat": (0x99, {"name": (0x00, 16, 1), "short": (0x10, 12, 1), "desc": (0x1C, 40, 3)}),
    "data/staffrolldata.dat": (0xB8, {"lines": (0x04, 20, 9)}),
    "data/enemy/enemydata*.dat": (62, {"name": (0x00, 12, 1)}),
    "data/character/characterdata*.dat": (47, {"name": (0x00, 12, 1)}),
}
# data/stage/stage*.dat: 16-byte developer label (S2, F1:..., not seen on screen), header, unit count at 0x25, then
# 25-byte units, u8 object count, 15-byte objects. Units and objects start with a 12-byte name.
STAGE_COUNT, STAGE_UNITS, STAGE_UNIT, STAGE_OBJECT, STAGE_NAME = 0x25, 0x26, 25, 15, 12
# The goals to win and to lose: u8 kind, u8 unit number from 1 (more numbers follow). Kind 2 is "Defeat %s" and "%s retreats",
# kind 4 to win "%s is next to the boulder", with the unit's name from this file.
STAGE_GOALS = {0x18: (2, 4), 0x1D: (2,)}

# One string per CRLF-ended line, addressed by line number.
LISTS = ["data/namelist.dat", "data/namelist_enemy.dat"] + [f"data/msg/{n}.dat" for n in (
    "chapter_title mapname msgData msgDataError msgDataOption msgDialog msgJudge msgMission msgNonEquip msgPursuit1 "
    "msgPursuit2 msgRange msgStatus msgWiFi msgWireless msgWorldMap prologue stagename").split()]

# Scenario opcode -> argument bytes, from the game's own parsers (vtable+8 of each command object).
# 0x01 and 0x02 hold text; opcodes absent here never occur in the 194 files.
ARGS = {
    0x00: 0, 0x03: 0, 0x04: 5, 0x05: 0, 0x06: 3, 0x07: 2, 0x08: 1, 0x09: 1, 0x0A: 2, 0x0B: 5, 0x0C: 5, 0x0D: 5, 0x0E: 3,
    0x0F: 3, 0x10: 2, 0x11: 7, 0x12: 5, 0x14: 4, 0x15: 3, 0x16: 2, 0x17: 4, 0x18: 4, 0x19: 1, 0x1A: 2, 0x1B: 3, 0x1C: 2,
    0x1D: 3, 0x1F: 2, 0x20: 1, 0x21: 1, 0x22: 4, 0x23: 2, 0x24: 4, 0x26: 5, 0x27: 3, 0x28: 1, 0x29: 2, 0x2A: 3, 0x2B: 3,
    0x2C: 3, 0x30: 1, 0x33: 3, 0x34: 1, 0x35: 4, 0x36: 3, 0x37: 6, 0x39: 3, 0x3A: 3, 0x3B: 5, 0x3E: 1, 0x41: 1, 0x43: 0,
    0x44: 2, 0x45: 0, 0x46: 0, 0x48: 3, 0x50: 1, 0x51: 0, 0x52: 2, 0x53: 2, 0x54: 1, 0x55: 2, 0x56: 1, 0x57: 3, 0x59: 2,
    0x5A: 2, 0x5B: 2, 0x5C: 3, 0x5D: 2, 0x5E: 2, 0x5F: 2, 0x60: 1, 0x61: 0, 0x62: 1, 0x63: 1, 0x64: 1, 0x65: 0}
LINES, CHOICES = 3, 5

KANA = re.compile(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]){3,}")


def cstr(d, o):
    e = d.index(b"\0", o)
    return d[o:e], e + 1


def scenario(d):
    """[(6 header bytes, [command])] of one scenario file. A command is (opcode, offset, arguments); the arguments are
    bytes, for a message ([line, line, line], 3 bytes), for a choice [(text, target command index)] * 5.
    Raises when the file does not end exactly at the last command."""
    events = []
    o = 3
    for _ in range(struct.unpack_from(">H", d, 1)[0]):
        head, count = d[o:o + 6], struct.unpack_from(">H", d, o + 6)[0]
        o += 8
        cmds = []
        for _ in range(count):
            op, at = d[o], o
            o += 1
            if op == 1:
                lines = []
                for _ in range(LINES):
                    s, o = cstr(d, o)
                    lines.append(s)
                cmds.append((op, at, (lines, d[o:o + 3])))
                o += 3
            elif op == 2:
                opts = []
                for _ in range(CHOICES):
                    s, o = cstr(d, o)
                    opts.append((s, struct.unpack_from(">H", d, o)[0]))
                    o += 2
                cmds.append((op, at, opts))
            else:
                cmds.append((op, at, d[o:o + ARGS[op]]))
                o += ARGS[op]
        events.append((head, cmds))
    if o != len(d):
        raise ValueError(f"parsed to {o:#x} of {len(d):#x}")
    return events


def layout(name):
    return next((v for k, v in TABLES.items() if re.fullmatch(re.escape(k).replace(r"\*", r"\d+"), name)), None)


def has_fields(name):
    return name.startswith("data/stage/") or layout(name) is not None


def fields(name, d):
    """[(record, field, line, offset, bytes)] of one table file; the raw fixed-width field, NUL padding included.
    StopIteration for a file without a layout."""
    if name.startswith("data/stage/"):
        end = STAGE_UNITS + d[STAGE_COUNT] * STAGE_UNIT  # of the units; the object count is here
        if end + 1 + d[end] * STAGE_OBJECT != len(d):
            raise ValueError(f"{name}: objects do not end the file")
        seen = {d[g + 1] - 1 for g, kinds in STAGE_GOALS.items() if d[g] in kinds}  # units the goals name on screen
        at = [(i, "goal" if i in seen else "name", STAGE_UNITS + i * STAGE_UNIT) for i in range(d[STAGE_COUNT])]
        at += [(i, "object", end + 1 + i * STAGE_OBJECT) for i in range(d[end])]
        return [(-1, "label", 0, 0, d[:16])] + [(i, f, 0, o, d[o:o + STAGE_NAME]) for i, f, o in at]
    if not layout(name):
        raise StopIteration(name)
    size, spec = layout(name)
    if len(d) % size:
        raise ValueError(f"{name}: {len(d)} bytes is not a multiple of {size:#x}")
    return [(r, f, i, r * size + at + i * n, d[r * size + at + i * n:r * size + at + i * n + n])
            for r in range(len(d) // size) for f, (at, n, lines) in spec.items() for i in range(lines)]
