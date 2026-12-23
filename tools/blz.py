"""blz.py: compress ARM9 and overlays exactly as the original build did.

compress(decompressed) gives back the original bytes for ARM9 and all three overlays (tests/test_identity.py). ndspy finds
the same matches but stops at the best saving, which differs on overlays 0 and 1. The original stops right after the
first token whose in-place unpacking would write past the data still to be read. ndspy.codeCompression decompresses."""
import struct

MAX_LEN = 18
MAX_DIST = 0x1002
ARM9_PLAIN = 0x4000  # ARM9 keeps its first 16 KB (the secure area) uncompressed


def compress(d, plain=0):
    """BLZ of `d`; its first `plain` bytes are stored as they are."""
    head, body = bytes(d[:plain]), bytes(d[plain:])
    done, read, stream = cut(tokens(body[::-1]), len(body))  # the format runs from the end backwards
    raw = body[:len(body) - done]
    packed = raw + stream[::-1]
    pad = -(len(head) + len(packed)) % 4
    footer = 8 + pad
    size = len(packed) + footer
    if size >= len(body):
        raise ValueError("does not shrink: store it uncompressed")
    return head + packed + b"\xff" * pad + struct.pack("<II", read + footer | footer << 24, len(body) - size)


def unpacked_len(stored):
    """Decompressed length of a stored module, from its footer."""
    return len(stored) + struct.unpack("<I", stored[-4:])[0]


def longest(d, pos):
    """(length, distance) of the longest match that ends before pos, the nearest one of that length; (0, 0) under 3."""
    best, at = 0, 0
    start = max(0, pos - MAX_DIST)
    room = min(len(d) - pos, MAX_LEN)
    while best < room:
        want = max(3, best + 1)
        q = d.rfind(d[pos:pos + want], start, pos) if want <= room else -1
        if q < 0:
            break
        n, top = want, min(room, pos - q)
        while n < top and d[q + n] == d[pos + n]:
            n += 1
        best, at = n, q
    return best, pos - at if best else 0


def tokens(d):
    """The whole of `d` as one stream: a flag byte, then 8 literals or (length - 3, distance - 3) pairs."""
    out = bytearray()
    pos = 0
    while pos < len(d):
        flag_at = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if pos >= len(d):
                break
            n, dist = longest(d, pos)
            if n:
                out[flag_at] |= 1 << bit
                out += ((n - 3) << 12 | dist - 3).to_bytes(2, "big")
                pos += n
            else:
                out.append(d[pos])
                pos += 1
    return bytes(out)


def cut(stream, total):
    """(bytes produced, bytes read, the stream up to there) at the point where the original stops."""
    done = at = 0
    while done < total:
        flag_at = at
        at += 1
        for bit in range(7, -1, -1):
            if done >= total:
                break
            if stream[flag_at] >> bit & 1:
                done += (stream[at] >> 4) + 3
                at += 2
            else:
                done += 1
                at += 1
            if total - done < len(stream) - at:
                return done, at, stream[:at]  # the last flag byte keeps its unused bits, as in the original
    return done, at, stream[:at]
