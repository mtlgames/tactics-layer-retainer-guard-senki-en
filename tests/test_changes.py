"""The finished image against the original: only what the translation means to change differs, everything it means to change
did change, every string reads back as the English of script/, and no Japanese is left in any of them."""
import re
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import art
import build
import engine
import gfx
import marks
import repack
import script
import unpack

pytestmark = pytest.mark.skipif(not build.ROM.is_file(), reason="no dump in rom/")

JAPANESE = re.compile(r"[\u3000-\u30ff\u4e00-\u9fff\uff00-\uff04\uff06-\uffef]")  # not the full-width ％, which dialogue needs
CODE = ("arm9", "ov0", "ov1", "ov2")
TOKEN = re.compile("%c(.)(.)" % engine.TOKEN)


@pytest.fixture(scope="module")
def orig():
    return build.ROM.read_bytes()


@pytest.fixture(scope="module")
def old(orig):
    return ndspy.rom.NintendoDSRom(orig)


@pytest.fixture(scope="module")
def new(orig):
    return ndspy.rom.NintendoDSRom(build.build(orig))


@pytest.fixture(scope="module")
def strings(old, new):
    """({source: (original, built)}, slots of the original, slots of the built image)."""
    fs, fs_new = unpack.files(old), unpack.files(new)
    slots, slots_new = list(script.slots(fs)), list(script.slots(fs_new))
    return ({n: (script.source(old, fs, n), script.source(new, fs_new, n)) for n in {s.src for s in slots}}, slots, slots_new)


def translated():
    """{id: (japanese, english)} as script/ has it."""
    return {r["id"]: (r["jp"], r["en"]) for rows in script.load().values() for r in rows}


def test_only_the_files_we_edit_differ_and_all_of_them_do(old, new, strings):
    fs, fs_new = unpack.files(old), unpack.files(new)
    assert list(fs) == list(fs_new)
    script_of = translated()
    want = {s.src for s in strings[1] if script_of.get(s.id, ("", ""))[1] not in ("", script_of.get(s.id, ("", ""))[0])}
    want = want - set(CODE) - {"banner"} | set(build.FONTS)
    pictures = {n for r in gfx.labels() for n in gfx.names_of(fs, r["file"])[:2 if r["how"] == "new" else 1]}  # cells: only new sprites
    pictures |= {art.Picture(fs, n).file for n in art.names()} | set(marks.moves(fs))
    changed = {n for n in fs if fs[n] != fs_new[n]}
    assert sorted(changed - want - pictures) == []
    assert sorted((want | pictures) - changed) == []


def test_the_rest_of_the_cartridge_stays(old, new):
    assert new.arm7 == old.arm7
    for name in ("name", "idCode", "developerCode", "arm9RamAddress", "arm9EntryAddress", "arm7RamAddress", "arm7EntryAddress"):
        assert getattr(new, name) == getattr(old, name), name
    assert len(new.files) == len(old.files)
    assert new.iconBanner[0x20:0x240] == old.iconBanner[0x20:0x240]  # the icon and its colours


def test_code_changes_only_where_a_patch_or_a_string_is(old, new, strings):
    sites = {"arm9": engine.SITES, "ov2": engine.OV2_SITES}
    for module in CODE:
        a, b = strings[0].get(module) or (repack.get_code(old, module), repack.get_code(new, module))
        base = script.CODE_BASE[module]
        ok = {addr - base + i for addr, _, _ in sites.get(module, ()) for i in range(4)}
        ok |= {i for s in strings[1] if s.src == module for start, end in s.spans for i in range(start, end)}
        end = len(a)
        if module == "arm9":
            end = struct.unpack_from("<I", a, engine.PARAMS)[0] - engine.RAM  # behind it: the autoload data, ours in front
            ok |= set(range(engine.KEYS - engine.RAM, engine.KEYS - engine.RAM + len(engine.keys())))
            ok |= {engine.HEAP_LITERAL - engine.RAM + i for i in range(4)} | {engine.PARAMS + i for i in range(8)}
            ok |= {repack.ARM9_END + i for i in range(4)}  # where the compressed module ends
        else:
            assert len(a) == len(b)
        assert [hex(base + i) for i in range(end) if a[i] != b[i] and i not in ok] == [], module


def test_text_files_keep_every_byte_that_is_not_text(strings):
    """Bytecode, record fields and line ends: both versions with their strings cut out are the same."""
    sources, slots, slots_new = strings
    cut = {}
    for k, group in enumerate((slots, slots_new)):
        for s in group:
            cut.setdefault(s.src, ([], []))[k].extend(s.spans)
    for n, spans in cut.items():
        if n in CODE or n == "banner":
            continue
        a, b = (script.splice(d, [(s, e, b"") for s, e in sp]) for d, sp in zip(sources[n], spans))
        assert a == b, n


def test_every_string_reads_back_in_english(old, new, strings):
    sources, _, slots_new = strings
    pool = engine.Pool()
    script.edits(old, script.english(), pool)
    texts = list(pool.ids)
    assert b"".join(t.encode("cp932") + b"\0" for t in texts) in repack.get_code(new, "arm9")

    def expand(m):
        return texts[(ord(m[1]) - 0x21) * 94 + ord(m[2]) - 0x21]
    want, wrong, japanese = translated(), [], []
    read = {s.id: TOKEN.sub(expand, s.read(sources[s.src][1])).replace("\n", script.NL) for s in slots_new}
    for i, (jp, en) in want.items():
        if read[i] != (en or jp):
            wrong.append((i, read[i], en))
        if JAPANESE.search(read[i]):
            japanese.append((i, read[i]))
    assert wrong[:10] == []
    assert japanese[:10] == []


def test_every_changed_picture_still_has_its_cells(old, new):
    fs, fs_new = unpack.files(old), unpack.files(new)
    for name in dict.fromkeys(r["file"] for r in gfx.labels()):
        pic, cer = gfx.names_of(fs, name)
        a, b = gfx.Bank(fs[pic], fs[cer]), gfx.Bank(fs_new[pic], fs_new[cer])
        assert len(a.cells) == len(b.cells), name
        for cell in b.cells:
            for o in cell:
                _, _, w, h, tile = b.place(o)
                assert tile * b.unit + w * h <= len(b.px), (name, tile)
