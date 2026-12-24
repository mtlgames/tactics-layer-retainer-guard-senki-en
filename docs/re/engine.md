# The code this translation adds

Source: `asm/hooks.s` (ARM, keystone), `tools/engine.py` (patched words, tables, the block), `tools/nftr.py` with
`fonts/latin.txt` (fonts). `tests/test_engine.py` runs the hooks in an emulated CPU and proves nothing else in ARM9 changes.

## Where it lives
One block at `020d93e0`, the old bottom of the heap (the end of the largest overlay). A third autoload entry in the module
parameters makes the start-up code copy it there; the word at `02005cf8` moves the heap's start behind it. So it is there
in every scene, and no overlay or arena touches it. The original room is not enough: ITCM's free 28 KB would do for the code,
but the string pool alone may pass that.

| Part | Size |
|---|---|
| hooks, entry table first | 0x500 reserved |
| letter widths, plate lettering (three sizes), plate widths, full-width forms | about 24 KB |
| string pool: address table and strings | grows with the script |
| buffers: one expanded line (512 bytes), the plate strip (160 x 16) | 3 KB |

`BLOCK_MAX` (64 KB) is what the block may take. See "Heap room" for why.

## Dialogue
The three typed-text functions placed letters at a byte count times 6. Now the count is a pen position in pixels: each letter
adds its own width, a full-width character 12. The canvas functions of the SDK already used the font's widths, so with the
proportional fonts every other string is right without a patch.

## String pool
A table field holds 12 to 40 bytes. A longer English line goes to the pool, and a 3-byte token (byte 02, two characters
from 0x21 up) takes its place. All strings but the dialogue and the plates are drawn by the SDK's text canvas function
`02037bc0` (nine call sites in the text object's class, `0201cae8` to `0201d114`); its first instruction now goes to
`draw_entry`, which expands tokens. The plate hook expands them too. So a token works in every field that is only copied
and drawn. It does not work in:
- messages and format strings: `script.py` refuses both;
- a string the game compares or cuts by bytes.

## Name plates
The game loads one 16 x 16 picture file per full-width letter, ten at most (`020258ac`), and freezes on a letter without a
picture. For a name that starts with a half-width letter, `plate_in` draws the whole name into a strip and hands the game
as many dummy letters as the strip has slots; `plate_fill` then puts each slot's slice in place of the dummy's pixels before
they go to VRAM. Letters come from the game's own plate pictures, closer together; the missing signs from `fonts/latin.txt`.
A name wider than its plate (`PLATES` in engine.py, by the address of the call) is drawn again in Font12 with thick strokes and
an outline, and if that is too wide too, with thin strokes. A plate with room on the screen can still be short of tiles: on the
unit data page the job's icon has the tiles of the seventh sprite, so its limit is 84, not 100.

## Party menu
The box beside the menu is an animation of `Common_Hensei` (310 opens, 312 is the same backwards). The keyboard for the team name
uses the same one and has no room to its left. So the party menu and its Sort menu show 313 and 315, which nothing used
(`OV2_SITES`), and `gfx.WIDER` puts a box 16 pixels wider into their cells 199-202.

## Name entry
The editor works on two-byte letters. `widen` turns the stored half-width name into full-width when the editor opens, `narrow`
turns it back when it closes. The hero may have 8 letters (6 before), the team 10. The key table holds Latin letters on every
page, and the keyboard pictures show the same letters (`tools/letter.py`): change one, change the other.

## Status header
Top right on the status screens: the costume's icon and its name, a sprite (`common/Subcommon` 117-151, in contests
`common/Sub_Contest`). Both are placed at x 178 by four instructions, `02042388` and `02042524` in ARM9 (party, battle),
`0208cbac` and `0208d334` in ov2 (contest); they say 166 now. Each name starts 18 pixels in, behind the icon (`l+N` in
`gfx/labels.tsv`), and the longest ends at x 252. `tools/debug/spritelog.lua` logs which code gives a sprite its cell and place.

## Heap room
Free heap in RAM dumps of the marker build (`tools/debug/heap.py`, block in place, 2026-12-24): battle of stage 50 764 KB,
battle of stage 0 980 KB, bag 1,060 KB, story 1,145 KB, party 1,203 KB, town and shops 1,260 KB, contest 1,300 KB, title
1,915 KB. The largest free block is within 80 KB of each number. So the 64 KB of `BLOCK_MAX` are a twelfth of what the
heaviest scene seen leaves free. Measure again if the block has to grow.

## Boxes
`docs/boxes.tsv` has the size of every box, `tools/textboxes.py` checks all text against it. How they were measured:
1. `tools/debug/marker.py` builds a ROM whose strings show their own tag and fill their box.
2. `tools/debug/drawlog.py JOBS.txt` logs position, alignment and text of every string drawn.
3. `tools/debug/boxshots.py` takes the shots that prove it. `tools/debug/force.lua` opens windows that need a second console,
   progress or a broken save, by changing one register at one address.

Read from the code only, because one console cannot open them: the wireless room and battle messages, the Wi-Fi errors, the
contest prize, "skills full" and "mastered a skill". Their rows say so.
`tools/debug/torture.tsv` (with `view.py --file`) has every printable ASCII character but `@`, which starts a code.

A name plate is empty for a frame or two when the cursor moves to another unit. The original does the same.
