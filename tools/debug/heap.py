"""heap.py RAM.bin..: free memory of the game's heap in 4 MB RAM dumps (warp.lua DUMPS=[[frame]]), tightest first.

The heap is one NNS expanded heap from the word at 02005cf8 up to 023e0000. The translation takes the block below it
(tools/engine.py), so what is free in the heaviest scene is the room that block has. docs/re/engine.md has the numbers."""
import struct
import sys

BASE, END, START = 0x02000000, 0x02400000, 0x02005CF8


def read(d):
    """(free bytes, largest free block, used bytes)."""
    def word(a):
        return struct.unpack_from("<I", d, a - BASE)[0]
    h = word(START)
    if d[h - BASE:h - BASE + 4] != b"HPXE":
        raise ValueError("no heap at its start: is this a RAM dump of the running game?")

    def sizes(a, tag):
        while a:
            if d[a - BASE:a - BASE + 2] != tag:
                raise ValueError(f"broken block at {a:08x}")
            yield word(a + 4)
            a = word(a + 12)
    free = list(sizes(word(h + 0x24), b"RF"))
    return sum(free), max(free, default=0), sum(sizes(word(h + 0x2C), b"DU"))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    rows = []
    for f in sys.argv[1:]:
        with open(f, "rb") as fh:
            try:
                rows.append((*read(fh.read()), f))
            except ValueError as e:
                print(f"{f}: {e}")
    for free, big, used, f in sorted(rows, key=lambda r: r[1])[:20]:
        print(f"free {free // 1024} KB, largest block {big // 1024} KB, used {used // 1024} KB  {f}")


if __name__ == "__main__":
    main()
