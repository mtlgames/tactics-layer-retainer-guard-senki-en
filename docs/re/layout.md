# ROM and memory layout, free space

## ROM (verified: header and file table)
- 64 MB image, used to 0x3FB483C. The last 0x4B7C4 bytes (309 KB) are 0xFF.
- 6,746 files; the gaps between them add up to 2.4 MB (largest 327 KB), and 485 KB are exact duplicate files. A repack
  that aligns files tightly can use the gaps. `tools/repack.py` keeps the original 0x200 alignment, so today all edits
  together may add 309 KB; it stops with an error when the image outgrows the cartridge.
- Files may move and grow: verified on 56 of the 280 debug scenes (every fifth) with 6,742 files moved (`tools/debug/moved.py`).
  All 56 came up; 50 proof shots were pixel-identical and 6 differed only in random draws and animation frames.
- ARM9 (0x428AC bytes) and all three overlays are compressed (BLZ). Module parameters at offset 0xB64; the word 0x14 into
  them is the RAM address where the compressed ARM9 ends. The word at 0x1000 is zero.
- `tools/blz.py` gives back all four modules byte for byte: longest match, nearest on ties. It stops after the first token
  whose in-place unpacking would write past the unread data (ndspy stops at the best saving and misses ov0 and ov1).
- Compression on files: LZ11 (first byte 0x11), 3,078 files with names ending `_LZ`. The 90 `_LZ.NCLR` files are stored
  plain. The rest is plain too, the scenarios included. `tools/nitro.py` decompresses; `tools/lz11.py` compresses all
  3,078 back byte for byte (longest match, farthest on ties, never distance 1, zero padding to 4 bytes).
- NARC archives: ndspy rewrites 2,711 of 2,917 byte for byte. The other 206 are uniform and body parts (`gra/form`) whose name
  table lists folders before files. No graphics-text row is in a NARC, so the build has no NARC writer.

## RAM
| Range | Use |
|---|---|
| `02000000`-`0206fe80` | ARM9 main, then zeroed data up to `02084380` |
| `02084380`- | one overlay at a time: ov0 to `020d93e0`, ov1 to `020cdb20`, ov2 to `020bd460` |
| up to `023e0000` | heap |
| `01ff8000`-`01ff8f60` | ITCM code; the rest of ITCM (28 KB) is the SDK's ITCM arena, start literal at `02005d04` |

**Space for our code:** the bottom of the heap, from `020d93e0` (verified: [engine.md](engine.md)). The ITCM arena, after raising
the literal at `02005d04`, was the other candidate; it is untested and not used.

Overlay use (guess, from their strings): ov0 town, story and Wi-Fi; ov1 battle; ov2 title, menus and wireless.
