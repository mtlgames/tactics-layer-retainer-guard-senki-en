"""lz11.py: compress the game's `_LZ` files (LZ11, first byte 0x11) exactly as the original tool did.

compress(decompressed) gives back the original file's bytes for the files in the dump (tests/test_identity.py). The rules,
read off the originals: at each position take the longest match in the last 4096 bytes, never at distance 1 (the BIOS
writes VRAM 16 bits at a time); between equal lengths take the farthest; then pad with zeros to a multiple of 4.
tools/nitro.py has the decompressor."""

MAX_LEN = 0x10110
MAX_DIST = 0x1000


def longest(d, pos):
    """(length, distance) of the match to use at pos, (0, 0) when none reaches 3 bytes."""
    best, at = 0, 0
    q = max(0, pos - MAX_DIST)
    room = min(len(d) - pos, MAX_LEN)
    while True:
        want = max(3, best + 1)
        if want > room:
            break
        q = d.find(d[pos:pos + want], q, pos - 2 + want)  # leftmost start, at most pos - 2
        if q < 0:
            break
        n = want
        while n + 32 <= room and d[q + n:q + n + 32] == d[pos + n:pos + n + 32]:
            n += 32
        while n < room and d[q + n] == d[pos + n]:
            n += 1
        best, at = n, q
        q += 1
    return best, pos - at if best else 0


def compress(d):
    d = bytes(d)
    if len(d) >= 1 << 24:
        raise ValueError("too long for LZ11's 24-bit size")
    out = bytearray(b"\x11" + len(d).to_bytes(3, "little"))
    pos = 0
    while pos < len(d):
        flag_at = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if pos >= len(d):
                break
            n, dist = longest(d, pos)
            if not n:
                out.append(d[pos])
                pos += 1
                continue
            out[flag_at] |= 1 << bit
            x = dist - 1
            if n <= 0x10:
                out += ((n - 1) << 12 | x).to_bytes(2, "big")
            elif n <= 0x110:
                out += ((n - 0x11) << 12 | x).to_bytes(3, "big")
            else:
                out += (1 << 28 | (n - 0x111) << 12 | x).to_bytes(4, "big")
            pos += n
    return bytes(out) + bytes(-len(out) % 4)
