"""armdis.py [ov0|ov1|ov2] TARGET..: disassemble or cross-reference the unpacked code (run tools/unpack.py first).

    python -X utf8 tools/armdis.py 02054660             the function at that address, up to its return
    python -X utf8 tools/armdis.py 02054660+0x40        that many bytes
    python -X utf8 tools/armdis.py ov2 x:020bb698       every bl/b to it and every literal holding it

The three overlays load at the same address: name the one to read (default ov0). All game code is ARM, not Thumb.
Literals are shown with the string they point at."""
import re
import struct
import sys
from pathlib import Path

from capstone import CS_ARCH_ARM, CS_MODE_ARM, Cs

CODE = Path(__file__).resolve().parents[1] / "work" / "unpack" / "code"


def load(overlay):
    out = []
    for p in sorted(CODE.glob("*.bin")):
        name, addr = p.stem.rsplit("_", 1)
        if name in ("arm9", overlay):
            out.append((int(addr, 16), p.read_bytes(), name))
    if not out:
        sys.exit("no code dump: run python -X utf8 tools/unpack.py")
    return out


def locate(blobs, v):
    return next(((d, v - a, a, n) for a, d, n in blobs if a <= v < a + len(d)), None)


def word(blobs, v):
    r = locate(blobs, v)
    return struct.unpack_from("<I", r[0], r[1])[0] if r and r[1] + 4 <= len(r[0]) else 0


def text(blobs, v):
    r = locate(blobs, v)
    if not r:
        return ""
    raw = r[0][r[1]:r[0].find(b"\0", r[1])]
    try:
        t = raw.decode("cp932")
    except UnicodeDecodeError:
        return ""
    return repr(t) if 1 < len(raw) < 80 and all(c.isprintable() or c == "\n" for c in t) else ""


def xref(blobs, target):
    for a, d, n in blobs:
        for i in range(0, len(d) - 3, 4):
            w = struct.unpack_from("<I", d, i)[0]
            if w == target:
                print(f"{n} literal {a + i:08x}")
            elif w >> 25 & 7 == 5:
                off = w & 0xFFFFFF
                off -= (off >> 23) << 24
                if a + i + 8 + off * 4 == target:
                    print(f"{n} {'bl' if w >> 24 & 1 else 'b'} {a + i:08x}")


def dis(blobs, start, size):
    r = locate(blobs, start)
    if not r:
        sys.exit(f"{start:08x} is in no loaded section")
    d, o = r[:2]
    cs = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    cs.skipdata = True
    end, pool = start, set()
    for k in range(0, size or 0x4000, 4):
        x = start + k
        if x in pool or o + k + 4 > len(d):
            continue
        ins = next(cs.disasm(d[o + k:o + k + 4], x))
        m, p, note = ins.mnemonic, ins.op_str, ""
        g = re.search(r"\[pc, #(-?\w+)\]", p)
        if g:
            at = x + 8 + int(g[1], 0)
            pool.add(at)
            note = f" ; ={word(blobs, at):08x} {text(blobs, word(blobs, at))}"
        if m.startswith("b") and not m.startswith("bl") and p.startswith("#") and int(p[1:], 16) < start + 0x3000:
            end = max(end, int(p[1:], 16))
        print(f"{x:08x} {m} {p}{note}")
        if not size and x >= end and (m == "pop" and "pc" in p or m == "bx"):
            break


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    blobs = load(args.pop(0) if args[0].startswith("ov") else "ov0")
    for q in args:
        if q.startswith("x:"):
            xref(blobs, int(q[2:], 16))
        else:
            a, _, n = q.partition("+")
            dis(blobs, int(a, 16), int(n, 0) if n else 0)


if __name__ == "__main__":
    main()
