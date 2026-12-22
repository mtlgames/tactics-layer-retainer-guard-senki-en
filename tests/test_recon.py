"""The recon notes hold against the original ROM: every Japanese string sits in a documented place (docs/re/)."""
import re
import sys
from pathlib import Path

import ndspy.rom
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import nitro
import tables
import unpack

pytestmark = pytest.mark.skipif(not unpack.ROM.is_file(), reason="no dump in rom/")
RE = ROOT / "docs" / "re"


def rows(name):
    lines = (RE / name).read_text(encoding="utf-8").splitlines()
    head = lines[0].split("\t")
    out = [ln.split("\t") for ln in lines[1:]]
    assert all(len(r) == len(head) for r in out)
    return [dict(zip(head, r)) for r in out]


@pytest.fixture(scope="module")
def rom():
    return ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes())


@pytest.fixture(scope="module")
def fs(rom):
    return unpack.files(rom)


def test_scenarios_parse_to_their_last_byte(fs):
    """Exact ends in all 194 files prove the opcode lengths; choice targets are command numbers, not byte offsets."""
    names = [n for n in fs if n.startswith("scenario/")]
    assert len(names) == 194
    messages = 0
    for n in names:
        for _, cmds in tables.scenario(fs[n]):
            for op, at, args in cmds:
                if op == 1:
                    messages += 1
                    assert all(len(s) < 64 for s in args[0]), (n, at)
                    assert all(s.decode("cp932") is not None for s in args[0])
                elif op == 2:
                    assert all(target < len(cmds) for _, target in args), (n, at)
    assert messages == 18433


def test_all_text_in_the_data_folder_has_a_layout(fs):
    """No kana outside a documented field, and every field is clean Shift-JIS padded with NULs."""
    for n, d in fs.items():
        if n.startswith(("scenario/", "gra/", "sound/", "dwc/")):
            continue
        if n in tables.LISTS:
            assert b"\0" not in d, n
            d.decode("cp932")
            continue
        try:
            found = tables.fields(n, d)
        except StopIteration:
            assert not tables.KANA.search(d), f"{n}: text without a layout"
            continue
        covered = bytearray(len(d))
        for rec, field, line, at, raw in found:
            text, _, pad = raw.partition(b"\0")
            text.decode("cp932")
            assert not pad.strip(b"\0"), (n, rec, field, line)
            covered[at:at + len(raw)] = b"\1" * len(raw)
        for m in tables.KANA.finditer(d):
            assert all(covered[m.start():m.end()]), (n, hex(m.start()))


def test_code_strings_are_where_the_list_says(rom):
    blobs = unpack.code(rom)
    listed = {}
    for r in rows("code_strings.tsv"):
        at, want = int(r["address"], 16), r["text"].replace("\\n", "\n").encode("cp932")
        blob = next((a, d) for n, a, d in blobs if n == r["binary"] and a <= at < a + len(d))
        assert blob[1][at - blob[0]:].startswith(want + b"\0"), r
        listed.setdefault(r["binary"], []).append((at, at + len(want)))
    # Long kana runs are never code by chance: each must be listed, or be one of the two name-entry kana tables.
    for n, a, d in blobs:
        for m in re.finditer(rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81\x5b){5,}", d):
            at = a + m.start()
            assert (n == "arm9" and 0x0205EE9A <= at < 0x0205F020) or any(
                s <= at < e for s, e in listed.get(n, [])), f"{n} {at:08x} {m[0].decode('cp932')}"


def test_graphics_rows_name_real_pictures(fs):
    """Each row's file exists and its cell numbers are inside that file's cell bank."""
    for r in rows("graphics.tsv"):
        assert r["state"] in ("todo", "scenery", "keep")
        paths = [p for e in ("NCGR", "NCBR") if (p := f"gra/{r['file']}.{e}") in fs]
        assert len(paths) == 1, r
        cells = [int(x) for x in re.findall(r"\d+", r["cells"])]
        if cells:
            stem = paths[0].rsplit(".", 1)[0]
            bank = fs.get(stem + ".NCER") or fs[re.sub(r"\d{3}$", "000", stem) + ".NCER"]
            assert max(cells) < len(nitro.cells(bank)[0]), r
