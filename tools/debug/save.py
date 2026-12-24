"""save.py NAME [options] | --cases: make a save file with chosen contents; the game itself writes it, checksum included.

    python -X utf8 tools/debug/save.py rich --all --money 99999999 --team WWWWWWWWWW
    python -X utf8 tools/debug/save.py --cases            the standard set for scene_states.py --sav-cases

Warps to a town map, writes the values into the running game, saves to slot 1 through its own menu, and keeps the result as
work/saves/NAME.dsv (8 KB EEPROM image plus DeSmuME's footer). No ROM pointers inside, so it survives rebuilds. Load it
with emu.py --sav FILE and the route in LOAD. The save packs its fields into bits under a CRC-32, which is why this goes
through the game instead of editing the file; fields: docs/re/scenes.md."""
import argparse
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / "tools"))
import unpack  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(SCRIPTS)
from pool import run_cmd  # noqa: E402

SAVES = ROOT / "work" / "saves"
LOAD = "1300 -;6 start;300 -;6 down;40 -;6 a;200 -;6 a;200 -;6 left;40 -;6 a;600 -"  # title > continue > slot 1 > yes
HERO, TEAM, MONEY, NAME = 0x200FA, 0x2010F, 0x20124, 21  # offsets into the progress object; both names have 21 bytes
SIZE = 0x2000 + 0x7A  # the EEPROM and the emulator's footer
CASES = {
    "start": ["--scenario", "67"],
    "stress_full": ["--all", "--money", "99999999", "--vars", "118=21,0=1,190=1,191=1"],
    "stress_names": ["--all", "--hero", "WWWWWWWW", "--team", "WWWWWWWWWW"],  # the most the English name entry takes
    "stress_small": ["--money", "1", "--hero", "I", "--team", "I"],
}


def parser():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", nargs="?")
    ap.add_argument("--cases", action="store_true")
    ap.add_argument("--rom", default=str(unpack.ROM))
    ap.add_argument("--scenario", type=int, default=67, help="town scenario to save in (default 67, every place open)")
    ap.add_argument("--all", action="store_true", help="whole party, three of everything, skills and items equipped")
    ap.add_argument("--hero")
    ap.add_argument("--team")
    ap.add_argument("--money", type=int)
    ap.add_argument("--vars", help="progress variables, 118=21,0=1")
    ap.add_argument("--poke", default="", help="more bytes: OFFSET=HEX;.. into the progress object")
    return ap


def make(a):
    pokes = [p for p in a.poke.split(";") if p]
    for off, text in ((HERO, a.hero), (TEAM, a.team)):
        if text:
            raw = text.encode("cp932")
            if len(raw) >= NAME:
                sys.exit(f"{text}: {len(raw)} bytes, at most {NAME - 1}")
            pokes.append(f"{off:x}={raw.ljust(NAME, bytes(1)).hex()}")
    if a.money is not None:
        pokes.append(f"{MONEY:x}={a.money.to_bytes(4, 'little').hex()}")
    out = ROOT / "work" / "debug" / "save" / a.name
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    blank = out / "blank.dsv"
    blank.write_bytes(b"\xff" * 0x2000)
    cmd = [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "emu.py"), a.rom, "--out", str(out / "run"), "--sav", str(blank),
           "--frames", "1700", "--timeout", "90", "--script", str(ROOT / "tools/debug/warp.lua"),
           "--var", f"SCENE=[[story_{a.scenario:03d}]]", "--var", f"POKE=[[{';'.join(pokes)}]]",
           "--var", "PRESS=[[200 -;6 x;60 -;6 a;200 -;6 a;200 -;6 left;40 -;6 a;400 -]]"]
    if a.all:
        cmd += ["--var", "ALL=1"]
    if a.vars:
        cmd += ["--var", f"SETVARS=[[{a.vars}]]"]
    for _ in range(2):
        rc = run_cmd(cmd, out / "emu.log", 1900)  # emu.py stops after 90 s, but may queue for a slot first
        got = list((out / "run").glob("*.dsv"))
        if rc == 0 and got and got[0].read_bytes()[:12] == b"TACTICSLAYER":
            SAVES.mkdir(parents=True, exist_ok=True)
            data = got[0].read_bytes()
            assert len(data) == SIZE, f"{a.name}: {len(data)} bytes, expected {SIZE}"
            (SAVES / f"{a.name}.dsv").write_bytes(data)
            return f"{a.name}: work/saves/{a.name}.dsv"
    return f"{a.name}: FAILED, no save written ({out})"


def main():
    a = parser().parse_args()
    if a.cases:
        todo = [parser().parse_args([n, "--rom", a.rom, *args]) for n, args in CASES.items()]
    elif a.name:
        todo = [a]
    else:
        parser().error("give a name or --cases")
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(make, todo))
    print("\n".join(res))
    return any("FAILED" in r for r in res)


if __name__ == "__main__":
    sys.exit(main())
