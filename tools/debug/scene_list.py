"""scene_list.py [FLAGS.txt]: write tools/debug/scenes.tsv, the list scene_states.py regen proves.

Menu rows come from FLAGS.txt (the output of flags.py; look at its proof shots first) or, without it, from the present
scenes.tsv. The numbered rows are made here from the ROM's own files:
  story_NNN      chapters 1-20 from their start, up to the place card
  story_NNN_EE   every story scenario with a scene of its own, at its first line
  battle_SS      all 72 stages            contest_CC   all 29 contests
Flags are relative addresses (warp.lua, `where`)."""
import sys
from pathlib import Path

import ndspy.rom

ROOT = Path(__file__).resolve().parents[2]
sys.path += [str(ROOT / "tools"), str(ROOT / "tools" / "debug")]
import unpack  # noqa: E402
import view  # noqa: E402

OUT = ROOT / "tools/debug/scenes.tsv"
SCN, STAGE, CONTEST = 0x10000518, 0x1000051C, 0x1000051E
HEAD = """# scene<TAB>flag<TAB>frames. The flag proves the scene is up; its address is relative (warp.lua, `where`).
# Written by tools/debug/scene_list.py: menu rows from flags.py, numbered rows from the ROM's files.
"""


def numbered():
    rows = [(f"story_{n:03d}", SCN, n, 1500) for n in range(1, 21)]
    lines = view.script(ndspy.rom.NintendoDSRom(unpack.ROM.read_bytes()))
    for n, ls in sorted(lines.items()):
        if n and n < view.BATTLES and n not in view.TYPED and any(op == 1 for _, op, _ in ls):
            rows.append((view.host(n, ls), SCN, n, 2900 if n == 1 else 1800 if n <= 20 else 900))  # chapters open slowly
    rows += [(f"battle_{s:02d}", STAGE, s, 1100) for s in range(72)]
    return rows + [(f"contest_{c:02d}", CONTEST, c, 1000) for c in range(1, 30)]


def main():
    num = numbered()
    mine = {r[0] for r in num}
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    menus = [l for l in src.read_text(encoding="utf-8").splitlines() if l and l[0] != "#" and l.split("\t")[0] not in mine]
    bad = [l for l in menus if "\t?" in l]
    if bad:
        sys.exit("no flag yet:\n" + "\n".join(bad))
    OUT.write_text(HEAD + "\n".join(l.split("\t#")[0] for l in menus) + "\n"
                   + "".join(f"{n}\t{a:08X}={v:02X}\t{f}\n" for n, a, v, f in num), encoding="utf-8", newline="\n")
    print(f"{len(menus)} menu scenes, {len(num)} numbered -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
