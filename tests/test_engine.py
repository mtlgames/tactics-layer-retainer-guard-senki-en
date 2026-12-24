"""The proportional fonts and the added code (tools/nftr.py, tools/engine.py, asm/hooks.s), the hooks run in an emulated CPU."""
import struct
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import engine
import nftr
import repack
import unpack

pytestmark = pytest.mark.skipif(not unpack.ROM.is_file(), reason="no dump in rom/")
FONTS = {12: "font/Font12.NFTR", 10: "font/Font10.NFTR"}
SCRATCH, STOP = 0x02300000, 0x02380000


@pytest.fixture(scope="module")
def rom():
    return ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes())


@pytest.fixture(scope="module")
def fs(rom):
    return unpack.files(rom)


@pytest.fixture(scope="module")
def pool():
    p = engine.Pool()
    for i in range(200):
        p.token(f"A string too long for its field, number {i}")
    return p


@pytest.fixture(scope="module")
def arm9(rom, fs, pool):
    return engine.install(repack.get_code(rom, "arm9"), fs, pool)


@pytest.fixture
def cpu(arm9, fs, pool):
    """call(address, r0, r1, ..) in a 4 MB RAM that holds the patched ARM9 and the block, as after the start-up code."""
    uc = pytest.importorskip("unicorn")
    from unicorn import arm_const as reg
    mu = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM | uc.UC_MODE_ARM946)
    mu.mem_map(engine.RAM, 0x400000)
    mu.mem_write(engine.RAM, arm9)
    data, bss, _ = engine.block(fs, pool)
    mu.mem_write(engine.HEAP, data + bytes(bss))

    def call(addr, *args):
        for i, a in enumerate(args):
            mu.reg_write(reg.UC_ARM_REG_R0 + i, a)
        mu.reg_write(reg.UC_ARM_REG_SP, STOP - 0x1000)
        mu.reg_write(reg.UC_ARM_REG_LR, STOP)
        mu.emu_start(addr, STOP, count=200000)
        assert mu.reg_read(reg.UC_ARM_REG_PC) == STOP, "did not return"
        return mu.reg_read(reg.UC_ARM_REG_R0)

    def text(addr):
        return bytes(mu.mem_read(addr, 600)).split(b"\0")[0]
    call.write, call.text, call.reg = mu.mem_write, text, lambda n: mu.reg_read(reg.UC_ARM_REG_R0 + n)
    return call


def hook(n):
    return engine.HEAP + 4 * n


@pytest.mark.parametrize("size", FONTS)
def test_font_saves_to_itself(fs, size):
    assert nftr.Font(fs[FONTS[size]]).save() == fs[FONTS[size]]


@pytest.mark.parametrize("size", FONTS)
def test_every_ascii_character_has_its_own_picture_and_width(fs, size):
    old, new = nftr.Font(fs[FONTS[size]]), nftr.Font(nftr.english(fs[FONTS[size]], size))
    seen = {}
    for c in nftr.ASCII:
        rows, (left, ink, advance) = new.rows(c), new.widths[new.glyph(c)]
        drawn = nftr.trim(rows)[1]
        assert drawn == ink and left + ink < advance <= new.w + 1, chr(c)
        assert (c == 0x20) == (not drawn), chr(c)
        seen.setdefault(tuple(nftr.trim(rows)[0]), []).append(chr(c))
    alike = [v for v in seen.values() if len(v) > 1]
    assert all(v in (["0", "O"], ["I", "|"]) for v in alike), alike  # 0 and O: the game's own font. No text uses |
    for code in (0x8140, 0x88C0, 0x8C8E):  # Japanese stays as it was
        assert new.rows(code) == old.rows(code) and new.widths[new.glyph(code)] == old.widths[old.glyph(code)]


def test_the_block_is_loaded_by_the_start_up_code(rom, fs, pool, arm9):
    """The third autoload entry names the block, its data lies where the start-up code copies from, the heap starts after it."""
    data, bss, _ = engine.block(fs, pool)
    first, last, src = struct.unpack_from("<3I", arm9, engine.PARAMS)
    entries = [struct.unpack_from("<3I", arm9, first - engine.RAM + i) for i in range(0, last - first, 12)]
    assert last - engine.RAM == len(arm9) and entries[-1] == (engine.HEAP, len(data), bss)
    at = src - engine.RAM + sum(n for _, n, _ in entries[:-1])
    assert arm9[at:at + len(data)] == data and at + len(data) == first - engine.RAM
    heap = struct.unpack_from("<I", arm9, engine.HEAP_LITERAL - engine.RAM)[0]
    assert heap == engine.HEAP + len(data) + bss and heap % 32 == 0
    assert len(data) + bss <= engine.BLOCK_MAX


def test_only_the_listed_places_change(rom, arm9):
    """Outside the patched words, the key table, the heap's start and the parameters, ARM9 stays as it was."""
    old = repack.get_code(rom, "arm9")
    ok = {a - engine.RAM + i for a, _, _ in engine.SITES for i in range(4)}
    ok |= set(range(engine.KEYS - engine.RAM, engine.KEYS - engine.RAM + len(engine.keys())))
    ok |= {engine.HEAP_LITERAL - engine.RAM + i for i in range(4)} | {engine.PARAMS + i for i in range(8)}
    end = struct.unpack_from("<I", old, engine.PARAMS)[0] - engine.RAM
    assert [hex(i) for i in range(end) if old[i] != arm9[i] and i not in ok] == []


def test_a_changed_original_is_refused(rom, fs, pool):
    d = bytearray(repack.get_code(rom, "arm9"))
    d[engine.SITES[0][0] - engine.RAM] ^= 1
    with pytest.raises(ValueError, match="expected"):
        engine.install(d, fs, pool)


def test_names_widen_and_narrow_back(cpu):
    """The name entry works on full-width letters: a name comes back as it went in, trailing spaces gone."""
    a, b, c = SCRATCH, SCRATCH + 0x100, SCRATCH + 0x200
    for name in ("Takumi", "A", "", "Anna-Lee 7", "abcdefghij", "X!?+ 0"):
        cpu.write(a, name.encode() + b"\0")
        cpu(hook(engine.WIDEN), b, a)
        assert cpu.text(b).decode("cp932") == "".join(engine.wide(x) for x in name)
        cpu(hook(engine.NARROW), c, b)
        assert cpu.text(c).decode() == name
    cpu.write(a, b"elevenchars\0")
    cpu(hook(engine.WIDEN), b, a)
    assert cpu.text(b) == b""
    cpu.write(b, "Ｊｏ　　".encode("cp932") + b"\0")
    cpu(hook(engine.NARROW), c, b)
    assert cpu.text(c) == b"Jo"


def test_dialogue_moves_by_the_width_of_the_letter(cpu, fs):
    widths = nftr.advances(nftr.english(fs[FONTS[12]], 12))
    assert widths[ord("i")] < widths[ord("m")]
    for c in b"iMm. A":
        cpu.write(STOP - 0x1000, bytes((c, 0, 0, 0)))
        cpu(hook(engine.TYPED), 7, 100, 9)
        assert cpu.reg(1) == 100 + widths[c]


def test_pool_refuses_what_its_buffer_cannot_hold():
    p = engine.Pool()
    assert p.token("a") == p.token("a") != p.token("b")
    assert all(engine.TOKEN == t[0] and min(t[1:]) > 0x20 for t in (p.token(str(i)) for i in range(300)))
    p.token("x" * 300)
    with pytest.raises(ValueError, match="too long"):
        p.table(0)
