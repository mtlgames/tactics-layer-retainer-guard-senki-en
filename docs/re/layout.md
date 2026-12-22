# ROM and memory layout, free space

## ROM (verified: header and file table)
- 64 MB image, used to 0x3FB483C. The last 0x4B7C4 bytes (309 KB) are 0xFF.
- 6,746 files; the gaps between them add up to 2.4 MB (largest 327 KB), and 485 KB are exact duplicate files. A repack
  that aligns files tightly can use the gaps. Whether any code reads by ROM address instead of file name is untested.
- ARM9 (0x428AC bytes) and all three overlays are compressed. Module parameters at offset 0xB64. The word at 0x1000 is zero.
- Compression on files: LZ11 (first byte 0x11), names ending `_LZ`. The rest is stored plain, the scenarios included.
  `tools/nitro.py` decompresses it; a compressor is still to be written.

## RAM
| Range | Use |
|---|---|
| `02000000`-`0206fe80` | ARM9 main, then zeroed data up to `02084380` |
| `02084380`- | one overlay at a time: ov0 to `020d93e0`, ov1 to `020cdb20`, ov2 to `020bd460` |
| up to `023e0000` | heap |
| `01ff8000`-`01ff8f60` | ITCM code; the rest of ITCM (28 KB) is the SDK's ITCM arena, start literal at `02005d04` |

**Space for hooks (candidate, untested):** the ITCM arena, after raising the literal at `02005d04`. Check first that nothing
allocates there (fill with a trap value and tour the game).

Overlay use (guess, from their strings): ov0 town, story and Wi-Fi; ov1 battle; ov2 title, menus and wireless.
