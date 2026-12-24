# Text drawn as graphics

**The list:** `docs/re/graphics.tsv`, one row per distinct text per file (state, file under `gra/`, cells, size, Japanese,
suggested English, notes). 424 rows are `todo`, 5 `scenery` (faint signs in town backgrounds and one event picture), 40
`keep` (already English, or no readable Japanese). The English column is a first suggestion: `glossary.md` wins.

| Group | Rows to redraw | What |
|---|---|---|
| `common/*` (12 files) | 286 | buttons, menu items, job names, headings, help labels |
| `bgimg/place/Place*` | 44 | location cards; each has a small English subtitle already |
| `contest/ContestBoard*`, `ContestName*` | 42 | 21 contest logos, each as a board and a strip |
| `bgimg/tutorial/Tutorial*` | 16 | screenshots of menus: redraw after the item names are final |
| `town/Sprite_Town` | 14 | town map labels |
| `bg/*` | 12 | title logo, name-entry keyboards |
| `calendar/effect_nextday` | 7 | weekday kanji, English below |
| `effect/034`, `effect/181` | 3 | battle shouts わ, ビシッ, バシッ |

Battle start, Congratulations, Ready Go, Time Up, Game Over and Win/Lose/Draw are already English. Chapter titles are text.

## How it is redrawn (all 424 rows, 2026-12-24)
- **Words on buttons, menus and labels:** `gfx/labels.tsv` and `gfx/signs.txt`, drawn by `tools/gfx.py` at build time from the
  player's own ROM. `tools/gfx.py rows` lists the rows nothing covers yet and fails when there is one.
- **Pictures:** `gfx/art/<name>.png` holds only the changed pixels; `tools/art.py` puts them in at build time. `NAME@cell` is one
  cell, `NAME@15_4-6` only sprites 4 to 6 of cell 15 (a shout without the sparks drawn over it).
- **Where the pictures come from:** `tools/letter.py` (keyboards, location cards, calendar, shouts, tutorials) and
  `tools/logos.py` (title logo, contest logos) clean the original and letter it. To change one, edit its recipe and run
  `tools/letter.py NAME`. It needs OpenCV; the build does not.
- **Square buttons** (font `stamp`): the game shows one that is not chosen at three quarters of its size and leaves out every
  fourth row and column. `tools/stamp.py` places the letters so that no stroke falls on one.
- **Emotion marks** (`gra/mes_efe`, `@iN>`): nine of them reach into the first letters of an English line, which starts further
  left than a Japanese one. `tools/marks.py` moves their frames left by just as much.
- **Wider party menu:** `gfx.WIDER` and [engine.md](engine.md), "Party menu".
- The tutorial pictures copy menu words: change `gfx/labels.tsv` or an item name and look at them again.

## How it was surveyed
`tools/nitro.py sheets` draws every picture through its cells or map. Four read-only reviewers read 115 sheets; the sheets
they found scrambled were redrawn after renderer fixes and read again. Portraits, weapons, map pieces, banners and one body
per outfit were checked separately: no lettering. A file-by-file comparison found no picture left off the sheets except the
244 name-plate letters.

**Seen only as a sample:** outfits (`form/Uniform`: one body per outfit in size M) and the battle-sprite parts in `chara/`
(one picture from each of 244 of the 2,608 archives: hair, limbs and clothes a few pixels wide). No lettering in either. If
the phase 8 tour shows some, add a row.

**On screen so far** (emulator, cold boot): title, main menu, play data, options, name entry, prologue, story scenes with
location cards, first battle. Every Japanese picture seen there has a row. Later screens wait for the debug tool (phase 2).

## Formats (verified: renders match the emulator)
Standard Nitro files. Things that were not obvious:
- NCBR holds linear pixels, and each sprite is its own w x h bitmap. NCGR holds 8x8 tiles.
- All cell banks use 1D mapping: byte offset = tile number x 32 << mode.
- 48 banks (enemies, weapons, calendar) have a transfer table: each cell counts its tiles from its own slice of the image.
- Double-size affine sprites are placed by the corner of the doubled box.
- Numbered sets share one bank (`ContestName001`-`021` use `ContestName000.NCER`); portraits `FaceNN_MM` use palette
  `FaceNN.NCLR` and `FaceLeft.NCER`.
- `common/*` cells come in normal and dimmed pairs, and animated buttons repeat the word in up to seven cells.
