"""The extracted script is complete, and every string goes back into the ROM byte for byte."""
import re
import sys
from collections import Counter
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import engine
import script
import tables
import unpack

pytestmark = pytest.mark.skipif(not unpack.ROM.is_file(), reason="no dump in rom/")

# Double-byte characters a string can hold: signs, kana, letters, level 1 and 2 kanji.
WIDE = rb"(?:\x81[\x40-\xfc]|\x82[\x4f-\xf1]|\x83[\x40-\xd6]|\x87[\x40-\x9c]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])"
# Character tables in ARM9 that are not text (docs/re/tables.md).
KEYBOARD = (0x0205C858, 0x0205D6C8)  # name entry: 8 pages of 66 keys, 7 bytes each
CHARSET = (0x0205D900, 0x0206A600)  # Unicode to Shift-JIS table


@pytest.fixture(scope="module")
def rom():
    return ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes())


@pytest.fixture(scope="module")
def fs(rom):
    return unpack.files(rom)


@pytest.fixture(scope="module")
def slots(fs):
    return list(script.slots(fs))


@pytest.fixture(scope="module")
def sources(rom, fs, slots):
    return {n: script.source(rom, fs, n) for n in {s.src for s in slots}}


def test_every_string_reads_and_writes_back(slots, sources):
    """encode(decode(bytes)) == bytes, line by line: no lossy character, no stray bytes behind a field's NUL."""
    for s in slots:
        d = sources[s.src]
        wrote = s.write(s.read(d))
        assert [(a, b) for a, b, _ in wrote] == s.spans, s.id
        for a, b, raw in wrote:
            assert raw == d[a:b], s.id


def test_all_strings_inserted_give_the_original_image(rom):
    """The whole script written back as its own translation, through the build without our code and fonts: the image comes
    out identical."""
    orig = unpack.ROM.read_bytes()
    text = {r["id"]: r["jp"] for rows in script.entries(rom).values() for r in rows}
    assert build.build(orig, text, with_engine=False) == orig


def test_files_in_script_are_the_extraction(rom):
    """script/ on disk holds every string of the ROM once, with its Japanese unchanged."""
    def bare(files):
        return {n: [{k: v for k, v in r.items() if k != "en"} for r in rows] for n, rows in files.items()}
    new, disk = script.entries(rom), script.load()
    assert bare(disk) == bare(new)
    ids = Counter(r["id"] for rows in disk.values() for r in rows)
    assert [i for i, n in ids.items() if n > 1] == []


def test_nothing_that_looks_like_text_is_left_out_of_the_files(fs, slots):
    """Blank every span and skipped field in scenario/ and data/: neither two double-byte characters in a row nor a lone
    one padded like a field stays, but for two number fields."""
    masked = {n: bytearray(d) for n, d in fs.items() if n.startswith(("scenario/", "data/"))}
    for s in slots:
        if s.src in masked:
            for a, b in s.spans:
                masked[s.src][a:b] = b"\1" * (b - a)
    skipped = script.skipped(fs)
    assert len({n for n, *_ in skipped}) == 72 + 6 + 1 + 84 + 1  # stages, unused object files, msgWiFi, characters, objectdata
    for n, a, b, _ in skipped:
        masked[n][a:b] = b"\1" * (b - a)
    text = re.compile(WIDE + rb"{2,}|(?<![^\0\1])" + WIDE + rb"\0{5,}")
    for n, d in masked.items():
        for m in text.finditer(bytes(d)):
            number = "enemydata" in n and m.start() == 0x3A or n == "data/contestcharadata.dat" and m.start() % 0x20 == 0xE
            assert number, (n, hex(m.start()), m[0])
        if n in tables.LISTS:
            assert not d.strip(b"\1\r\n"), n


def test_nothing_that_looks_like_text_is_left_out_of_the_code(rom, slots):
    """Every string a pointer names, and every NUL-ended run of wide characters, is a slot, listed as not text, or in a
    character table."""
    known = {(r.split("\t")[0], int(r.split("\t")[1], 16))
             for r in script.CODE_LIST.read_text(encoding="utf-8").splitlines()[1:]}
    assert {(s.src, script.CODE_BASE[s.src] + s.spans[0][0]) for s in slots if s.out == "code"} <= known
    blobs = unpack.code(rom)
    words = {}
    for n, _, d in blobs:
        words[n] = words.get(n, set()) | {int.from_bytes(d[i:i + 4], "little") for i in range(0, len(d) - 3, 4)}
    text = re.compile(rb"(?<![^\0])(?:[\n -~]|" + WIDE + rb")*" + WIDE + rb"(?:[\n -~]|" + WIDE + rb")*(?=\0)")
    for n, base, d in blobs:
        refs = words[n] if n != "arm9" else set().union(*words.values())
        for m in text.finditer(d):
            at, wide = base + m.start(), len(re.findall(WIDE, m[0]))
            if (n, at) in known or n == "arm9" and (KEYBOARD[0] <= at < KEYBOARD[1] or CHARSET[0] <= at < CHARSET[1]):
                continue
            likely = wide >= 4 and wide * 2 >= 0.75 * len(m[0])
            assert at not in refs and not likely, (n, hex(at), m[0].decode("cp932", "replace"))


def test_a_changed_line_lands_and_the_rest_stays(rom, fs):
    """Longer and shorter English in each kind of source, read back from the built image."""
    orig = unpack.ROM.read_bytes()
    first = {}
    for s in script.slots(fs):
        if s.read(script.source(rom, fs, s.src) if s.src in script.CODE_BASE or s.src == "banner" else fs[s.src]):
            first.setdefault(s.box, s)
    english = {s.id: "Ab"[:s.limit] + ("[n]c" if len(s.spans) > 1 and s.src != "banner" else "") for s in first.values()}
    english |= {first[box].id: "Ａｂ" for box in script.PLATES}
    english[first["message"].id] ="@w30>" + "x" * 58 + "[n]second[n]third"
    new = ndspy.rom.NintendoDSRom(build.build(orig, english))
    got = {r["id"]: r["jp"] for rows in script.entries(new).values() for r in rows}
    want = {r["id"]: r["jp"] for rows in script.entries(rom).values() for r in rows}
    assert got == want | english


def test_a_list_line_the_game_would_cut_goes_to_the_pool(rom, fs):
    """0201dc78 cuts a line at its caller's size, 41 with the NUL for msgDialog. A %s line cannot go to the pool: refused."""
    line = "Nintendo Wi-Fi Connection setup will start."
    with pytest.raises(ValueError, match="at most 40"):
        script.edits(rom, {"msgDialog_043": line})
    got = script.edits(rom, {"msgDialog_043": line}, engine.Pool())["data/msg/msgDialog.dat"].split(b"\r\n")
    assert len(got[43]) == 3 and got[43][0] == engine.TOKEN
    with pytest.raises(ValueError, match="format string"):
        script.edits(rom, {"msgDialog_026": "%s" + "x" * 40}, engine.Pool())
    jp = fs["data/msg/msgDialog.dat"].split(b"\r\n")
    assert [i for i, x in enumerate(jp) if len(x) > script.LIST_BYTES["msgDialog"]] == [6]


def test_dialogue_with_a_half_width_percent_sign_is_refused(rom):
    """The dialogue renderer formats its text: "30% of" came out as "300f" in the viewer. The original's own line may keep its."""
    with pytest.raises(ValueError, match="full-width"):
        script.edits(rom, {"052_03_017": "about 30% of all"})
    script.edits(rom, {"052_03_017": "about 30％ of all"})


def test_a_line_has_room_for_the_longest_name(rom):
    """64 bytes with the hero's name in hang the game. The name may have eight two-byte letters."""
    script.edits(rom, {"103_13_072": "x" * 47 + "@un>"})
    with pytest.raises(ValueError, match="hangs"):
        script.edits(rom, {"103_13_072": "x" * 48 + "@un>"})


def test_lines_that_cannot_go_in_are_all_named(rom):
    """Too long, half-width letters among full-width ones on a plate (freezes the battle), an unknown id."""
    bad = {"itemdata_001_name": "x" * 17, "enemydata_001": "Ｌisa","001_01_013": "x" * 64, "nowhere": "x"}
    with pytest.raises(ValueError, match="4 lines cannot") as e:
        script.edits(rom, bad)
    assert all(f"\n{i}: " in str(e.value) for i in bad)
