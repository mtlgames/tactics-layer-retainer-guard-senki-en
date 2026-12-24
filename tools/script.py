"""script.py extract: every string of the original ROM -> script/**/*.json. Running it again keeps the English.

One JSON list per source file, one entry per line: {"id", "speaker" (messages only), "box", "jp", "en"}.
    [n]                 line break; a message, description or choice is one entry with its lines joined by it
    @w30> @un> %s ...   the game's own codes, kept as they are (docs/re/text.md)
An entry with empty "en" stays Japanese in the build. tools/build.py calls edits() to put the English back.

Each string is a Slot: the byte spans of its lines in one source (a data file, a code module or the banner). Reading and
writing both go through it, so tests/test_script.py can prove that every span reads and writes back unchanged."""
import json
import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

import ndspy.rom
from ndspy import _common

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repack
import tables
import unpack

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "script"
CODE_LIST = ROOT / "docs/re/code_strings.tsv"
NL = "[n]"
CODE_BASE = {"arm9": 0x02000000, "ov0": 0x02084380, "ov1": 0x02084380, "ov2": 0x02084380}
TRANSLATED_KINDS = ("text", "wifi")  # of code_strings.tsv; the others are never drawn, or compared with a key press
FIELD_NAMES = (0x020BB698, 0x020BB748)  # ov2: battlefield names, 16-byte slots
MESSAGE_BYTES, CHOICE_BYTES = 63, 33  # longest line the parsers of commands 01 and 02 keep
# The names the player enters, put into a dialogue line before it is shown: 8 and 10 letters, two bytes each when they come from a
# Japanese save. A line that then has 64 bytes hangs the game (seen with view.py: 63 is fine).
NAME_BYTES = {b"@un>": 16, b"@tn>": 20}
PLATES = ("namelist", "namelist_enemy", "enemydata.name")  # drawn from one picture per letter (docs/re/text.md, Name plate)
UNUSED = ("data/msg/msgWiFi.dat",)
# Developer's labels of units, sprites and scenery ("出撃配置", "EV_リサ", "S18-石柱"): loaded, never drawn. docs/re/tables.md
LABELS = ("stage.name", "stage.object", "characterdata.name", "objectdata.name")
# Boxes of the strings in code: module, first and last address, box. Positions: docs/boxes.tsv
CODE_BOXES = (
    ("arm9", 0x0205D708, 0x0205D708, "option_sample"),
    ("arm9", 0x0206AE08, 0x0206AE08, "hero"), ("arm9", 0x0206AE0F, 0x0206AE0F, "team"),
    ("ov0", 0x020CFB65, 0x020CFB79, "wifi_code"), ("ov0", 0x020D37E8, 0x020D3D65, "wifi"),
    ("ov1", 0x020CC9F7, 0x020CCAAA, "notice"), ("ov1", 0x020CD721, 0x020CD721, "reward"),
    ("ov2", 0x020BB698, 0x020BB738, "battlefield"),
    ("ov2", 0x020BBD80, 0x020BBD80, "prize"), ("ov2", 0x020BBFBD, 0x020BBFBD, "skills_full"),
    ("ov2", 0x020BC04B, 0x020BC04B, "notice"), ("ov2", 0x020BC0BC, 0x020BC0BC, "room_title"),
    ("ov2", 0x020BC107, 0x020BC107, "room_wait"), ("ov2", 0x020BC11E, 0x020BC11E, "room_prompt"),
    ("ov2", 0x020BC1D0, 0x020BC4A3, "event_title"), ("ov2", 0x020BC4B3, 0x020BC4B3, "event_help"),
    ("ov2", 0x020BC4DC, 0x020BC4DC, "event_title"),
    ("ov2", 0x020BC87E, 0x020BC87E, "hero"), ("ov2", 0x020BC885, 0x020BC885, "team"),
    ("ov2", 0x020BC95B, 0x020BC99B, "notice"))
# Lists whose lines are copied to fixed buffers and cut there: the size every caller of the line reader 0201dc78 asks for, less
# the final NUL (docs/re/tables.md). msgDataError, msgMission and msgWireless are read another way.
LIST_BYTES = {"namelist": 20, "namelist_enemy": 15, "msgNonEquip.equip": 15, "msgNonEquip": 31, "msgPursuit1": 31,
              "msgPursuit2": 31, "msgRange": 31, "msgStatus": 31, "msgJudge": 32, "msgData": 39, "stagename": 39,
              "chapter_title": 39, "mapname": 39, "msgDialog": 40, "msgWorldMap": 40, "msgDataOption": 63, "prologue": 63}
LINE_BOXES = {  # lists whose lines go to different places: last line number of each box
    "msgNonEquip": ((13, "equip"), (15, "hidden"), (16, "reward"), (19, "reward_help"), (21, "learned"), (22, "no_skill")),
    "msgStatus": ((3, "number"), (13, "label"), (17, "label_low"), (18, "range"), (19, "area"), (20, "cost"), (21, "effect"),
                  (22, "shape"), (23, "special"), (25, "weapon"))}
BANNER_TITLES =[(0x240 + i * 0x100, 0x340 + i * 0x100) for i in range(6)]
JUDGE_BOXES = ("intro", "comment")  # judge.dat: six lines, two boxes of three


@dataclass
class Slot:
    id: str
    out: str  # script/<out>.json
    src: str  # file in the ROM, "arm9", "ov0".."ov2" or "banner"
    box: str
    spans: list  # [(start, end)] per line; a fixed field keeps its size, any other span is replaced whole
    limit: int  # bytes per line
    fixed: bool = False
    speaker: str = None

    def read(self, d):
        if self.src == "banner":
            s, e = self.spans[0]
            return d[s:e].decode("utf-16le").rstrip("\0").replace("\n", NL)
        lines = [d[s:e].split(b"\0")[0].decode("cp932") for s, e in self.spans]
        if len(lines) == 1:
            return lines[0].replace("\n", NL)
        while lines and not lines[-1]:
            lines.pop()
        return NL.join(lines)

    def write(self, text, pool=None):
        """[(start, end, bytes)] that put `text` into the source. A line too long for its place goes to `pool`
        (tools/engine.py) where the game draws the string through its text canvas. ValueError when it does not fit."""
        if self.src == "banner":
            raw = text.replace(NL, "\n").encode("utf-16le")
            if len(raw) > 0xFE:
                raise ValueError(f"{self.id}: banner title over 127 characters")
            return [(s, e, raw.ljust(e - s, b"\0")) for s, e in self.spans]
        lines = text.split(NL) if len(self.spans) > 1 else [text.replace(NL, "\n")]
        if len(lines) > len(self.spans):
            raise ValueError(f"{self.id}: {len(lines)} lines, the box has {len(self.spans)}")
        out = []
        for (s, e), line in zip(self.spans, lines + [""] * len(self.spans)):
            raw = line.encode("cp932")
            if len(raw) > self.limit and pool and self.box != "message":
                if "%" in line:
                    raise ValueError(f"{self.id}: a format string cannot go to the pool, at most {self.limit} bytes: {line}")
                raw = pool.token(line)
            if len(raw) > self.limit:
                raise ValueError(f"{self.id}: {len(raw)} bytes, at most {self.limit}: {line}")
            out.append((s, e, raw.ljust(e - s, b"\0") if self.fixed else raw))
        return out


def scenario_slots(name, d, names):
    """Messages and choices. The speaker is the last argument of the newest command 04, a line number of namelist.dat."""
    n = name[-7:-4]
    for e, (_, cmds) in enumerate(tables.scenario(d)):
        speaker = None
        for c, (op, at, args) in enumerate(cmds):
            if op == 4:
                speaker = names[struct.unpack(">H", args[3:5])[0]]
            if op not in (1, 2):
                continue
            spans, o = [], at + 1
            for text in args[0] if op == 1 else [t for t, _ in args]:
                spans.append((o, o + len(text)))
                o += len(text) + (1 if op == 1 else 3)  # NUL, and a choice's target
            yield Slot(f"{n}_{e:02d}_{c:03d}", f"scenario/scenario{n}", name, "message" if op == 1 else "choice", spans,
                       MESSAGE_BYTES if op == 1 else CHOICE_BYTES, speaker=speaker if op == 1 else "(choice)")


def table_slots(name, d):
    stem = name.rsplit("/", 1)[1][:-4]
    base = re.sub(r"\d+$", "", stem)
    out = "data/" + base
    rows = {}
    for rec, field, line, at, raw in tables.fields(name, d):
        if field == "label" or f"{base}.{field}" in LABELS:  # see skipped()
            continue
        if base == "judge":
            field = JUDGE_BOXES[line // 3]
        rows.setdefault((rec, field), []).append((at, at + len(raw)))
    for (rec, field), spans in rows.items():
        if base != stem:  # one record per file (enemy, character), or a stage's units
            id_ = f"{base}_{stem[len(base):]}" + (f"_{field}_{rec:02d}" if base == "stage" else "")
        else:
            id_ = f"{base}_{rec:03d}_{field}"
        yield Slot(id_, out, name, f"{base}.{field}", spans, spans[0][1] - spans[0][0], fixed=True)


def list_slots(name, d):
    stem = name.rsplit("/", 1)[1][:-4]
    o = 0
    for i, line in enumerate(d.split(b"\r\n")):
        part = next((f".{b}" for last, b in LINE_BOXES.get(stem, ()) if i <= last), "")
        limit = LIST_BYTES.get(stem + part, LIST_BYTES.get(stem, 0x400))
        if len(line) > limit and stem == "msgDialog":  # line 6 loses its last character in the original too
            limit = len(line)
        yield Slot(f"{stem}_{i:03d}", f"msg/{stem}", name, stem + part, [(o, o + len(line))], limit)
        o += len(line) + 2


def code_slots():
    """A string in code keeps its place: the next one follows directly, so the English has the Japanese length."""
    for row in CODE_LIST.read_text(encoding="utf-8").splitlines()[1:]:
        module, addr, _, kind, text = row.split("\t")
        if kind not in TRANSLATED_KINDS:
            continue
        a = int(addr, 16)
        size = len(text.replace("\\n", "\n").encode("cp932"))
        field = module == "ov2" and FIELD_NAMES[0] <= a < FIELD_NAMES[1]
        o = a - CODE_BASE[module]
        box, = [b for m, first, last, b in CODE_BOXES if m == module and first <= a <= last]
        yield Slot(f"{module}_{addr}", "code", module, box, [(o, o + (16 if field else size))],
                   15 if field else size, fixed=True)


def skipped(fs):
    """[(file, start, end, reason)]: strings left out of the script. tests/test_script.py fails on any other."""
    return [(n, 0, 16, "developer's stage label (S1, F1:...)") for n in fs if n.startswith("data/stage/")] + \
           [(n, 0, 16, "never loaded: the game reads data/objectdata.dat") for n in fs if n.startswith("data/object/")] + \
           [(n, 0, len(fs[n]), "never loaded: no path to it in the code") for n in UNUSED] + \
           [(n, at, at + len(raw), "developer's label, never drawn") for n in fs if tables.has_fields(n)
            for _, field, _, at, raw in tables.fields(n, fs[n])
            if f"{re.sub(r'[0-9]+$', '', n.rsplit('/', 1)[1][:-4])}.{field}" in LABELS]


def slots(fs):
    """Every slot of the ROM, empty strings included. fs: {name: bytes} from unpack.files()."""
    names = fs["data/namelist.dat"].decode("cp932").split("\r\n")
    names[1] = "タクミ"  # %s, the hero: the player may rename him
    for name, d in fs.items():
        if name.startswith("scenario/"):
            yield from scenario_slots(name, d, names)
        elif name in UNUSED:
            continue
        elif name in tables.LISTS:
            yield from list_slots(name, d)
        elif tables.has_fields(name):
            yield from table_slots(name, d)
    yield from code_slots()
    yield Slot("banner", "banner", "banner", "banner", BANNER_TITLES, 0xFE, fixed=True)


def source(rom, fs, name):
    if name == "banner":
        return bytes(rom.iconBanner)
    return repack.get_code(rom, name) if name in CODE_BASE else fs[name]


def entries(rom):
    """{script file: [entry]} of the original, blank strings left out."""
    fs = unpack.files(rom)
    cache, out = {}, {}
    for s in slots(fs):
        if s.src not in cache:
            cache[s.src] = source(rom, fs, s.src)
        jp = s.read(cache[s.src])
        if jp:
            who = {"speaker": s.speaker} if s.speaker is not None else {}
            out.setdefault(s.out, []).append({"id": s.id, **who, "box": s.box, "jp": jp, "en": ""})
    return out


def splice(d, writes):
    """d with every (start, end, bytes) replaced."""
    out, at = [], 0
    for s, e, raw in sorted(writes):
        if s < at:
            raise ValueError(f"overlapping writes at {s:#x}")
        out += [d[at:s], raw]
        at = e
    return b"".join(out + [d[at:]])


def plate_letters(fs):
    """The characters a name plate can show; it skips full-width spaces."""
    codes = re.findall(r"gra/font/name/font([0-9a-f]{4})\.ncgr", "\n".join(fs).lower())
    return {bytes.fromhex(c).decode("cp932") for c in codes} | {"　"}


def plate_problem(text, letters):
    """Why a name plate cannot show `text`: hooks.s draws half-width names, the game's own code full-width ones."""
    if text.isascii():
        return "" if text.isprintable() else "a control character"
    no = sorted(set(text) - letters)
    return f"no name-plate picture for {no}, the game freezes (all half-width, or full-width letters it has)" if no else ""


def shown_bytes(line):
    """The bytes of a dialogue line with its codes and the longest names in it."""
    raw = line.encode("cp932", "replace")
    for code, n in NAME_BYTES.items():
        raw = raw.replace(code, bytes(n))
    return len(raw)


def edits(rom, english, pool=None):
    """{source name: new bytes} for {id: text}; every line that does not fit is named in one ValueError. pool: takes the
    lines too long for their place."""
    fs = unpack.files(rom)
    writes, bad, left, letters = {}, [], dict(english), plate_letters(fs)
    for s in slots(fs):
        text = left.pop(s.id, None)
        if not text:
            continue
        try:
            if s.box in PLATES and text != s.read(fs[s.src]) and (why := plate_problem(text, letters)):
                raise ValueError(f"{s.id}: {why}")
            if s.box in ("message", "choice") and text != s.read(fs[s.src]):
                if "%" in text:
                    raise ValueError(f"{s.id}: dialogue goes through printf (30% of -> 300f): write the full-width ％")
                if long := [x for x in text.split(NL) if shown_bytes(x) > MESSAGE_BYTES]:
                    raise ValueError(f"{s.id}: over {MESSAGE_BYTES} bytes with the longest name, the game hangs: {long[0]}")
            writes.setdefault(s.src, []).extend(s.write(text, pool))
        except ValueError as e:  # UnicodeEncodeError is one too
            bad.append(str(e) if s.id in str(e) else f"{s.id}: {e}")
    bad += [f"{i}: no such string in the ROM" for i, t in left.items() if t]
    if bad:
        raise ValueError(f"{len(bad)} lines cannot be inserted:\n" + "\n".join(bad))
    out = {name: splice(source(rom, fs, name), w) for name, w in writes.items()}
    if "banner" in out:
        b = bytearray(out["banner"])
        struct.pack_into("<H", b, 2, _common.crc16(b[0x20:0x840]))
        out["banner"] = bytes(b)
    return out


def load():
    """{script file: [entry]} from disk."""
    return {p.relative_to(SCRIPT).with_suffix("").as_posix(): json.loads(p.read_text(encoding="utf-8"))
            for p in sorted(SCRIPT.rglob("*.json"))}


def dump(name, rows):
    p = SCRIPT / f"{name}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    body = ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    p.write_text(f"[\n{body}\n]\n", encoding="utf-8", newline="\n")


def english():
    """{id: English} of every translated entry on disk."""
    return {r["id"]: r["en"] for rows in load().values() for r in rows if r["en"]}


def main():
    if sys.argv[1:] != ["extract"]:
        sys.exit(__doc__)
    kept = english()
    new = entries(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))
    lost = kept.keys() - {r["id"] for rows in new.values() for r in rows}
    if lost:
        sys.exit(f"nothing written: {len(lost)} translated ids are gone: {sorted(lost)[:10]}")
    for name, rows in new.items():
        for r in rows:
            r["en"] = kept.get(r["id"], "")
        dump(name, rows)
    print(f"{sum(map(len, new.values()))} strings in {len(new)} files, {len(kept)} with English -> script/")


if __name__ == "__main__":
    main()
