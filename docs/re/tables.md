# Text outside the scenarios

Exact offsets and widths: `tools/tables.py`. `tests/test_recon.py` proves that no kana in `data/` lies outside a listed
field and that every field is clean Shift-JIS padded with NULs. (verified; record sizes also match the multiply constants in
the loaders, `0201f568` to `02021220`.)

## Fixed-width records (`data/*.dat`)
No pointers: code multiplies the record number by the record size. Names are 16 bytes and description lines 40 bytes in the
file; the item, skill, weapon, armour and cloth getters copy them to 21- and 41-byte buffers.

| File | Record | Count | Text |
|---|---|---|---|
| weapondata | 0xA4 | 101 | name, 3 description lines |
| protectordata | 0xA2 | 251 | name, 3 lines |
| itemdata | 0x9B | 51 | name, 3 lines |
| skilldata | 0xAC | 190 | name, 3 lines |
| clothdata | 0x98 | 72 | name, 3 lines |
| freemapdata | 0x8A | 33 | name, 3 lines |
| contestdata | 0xFC | 30 | name, 3 lines, 3 intro lines of 32 bytes |
| contestcharadata | 0x20 | 176 | name, 12 bytes |
| questiondata | 0xAE | 111 | 3 question lines of 32, 3 answers of 24 |
| judge | 0xD2 | 64 | 6 lines of 32 |
| Playdata_Chara | 0x99 | 46 | full name 16, kana name 12 (gives the readings), 3 lines |
| posdata | 0x67 | 14 | 2 lines of 40 |
| objectdata | 0x1A | 8 | name 16 |
| staffrolldata | 0xB8 | 125 | 9 fields of 20 |
| enemy/enemydata000..377 | 62 | 1 each | name, **12** bytes |
| character/characterdata000..083 | 47 | 1 each | name, 12 bytes |
| stage/stage000..071 | see tables.py | - | 16-byte developer label, units of 25 bytes, name 12; then u8 count and objects of 15 bytes, name 12 |
| object/objectdata000..005 | 0x1A | 1 each | never loaded (no path to them in code): old copies of objectdata |

A 12-byte name holds 11 half-width letters (12 if the reader does not need the NUL: untested). Longer names or lines go to
the string pool (engine.md); the record keeps its size.

**Which names are drawn** (verified in phase 5 with the marker build and the plate hook of `tools/debug/drawlog.lua`):
- Story stages (0, 13, 36) show `enemydata` on the battle plate. Free battles (41, 50) show `namelist_enemy`: set-up
  (`0209ed44` in overlay 1) copies a random line, 16 bytes, over the enemy's name.
- `stage` names and objects, `characterdata` and `objectdata` are developer's labels (`EV_リサ`, `出撃配置`, `オウマ最終`,
  `S18-石柱`) and stay out of the script (`LABELS` in `tools/script.py`). They are in RAM during a battle, but no plate or text
  showed one: cursor sweeps over stages 0, 13, 36, 41 and 50, and 75 menu scenes. With the object of stage 36 loaded, a read
  watch on its name saw no read. `characterdata` rests on the scenes alone.
- The exception: the units a stage's goals name (`Defeat %s`, `%s retreats`). The goals stand in the header, to win at 0x18, to
  lose at 0x1d: u8 kind (line of `msgMission`), u8 unit number from 1. These 31 names are `stage.goal` in the script
  (`STAGE_GOALS` in `tools/tables.py`). Found by the phase 8 sheets: "Defeat ガラーシャ".
- The play data takes its names from `Playdata_Chara`, the kana one (`.short`) in the list and on the plate. No screen was seen
  to draw the full name; it stays in the script because it gives the characters' real names.
- `data/msg/msgWiFi.dat` has no path to it in any code module: never loaded, not in the script.

## Line lists (`namelist`, `namelist_enemy`, 18 files in `data/msg/`)
CRLF-separated Shift-JIS, addressed by line number: never add or drop a line. Some hold `%s` and `%d`, and `msgDialog` has
bare 0x0A bytes as line breaks inside an entry. `namelist` is read as 142 lines into 21-byte slots (`0201f568`).
Most lists are copied line by line by `0201dc78` (r0 to, r1 size with the NUL, r2 from), which cuts what does not fit. Sizes by
file, from its 25 callers: `LIST_BYTES` in `tools/script.py`. The build sends longer lines to the string pool (engine.md). The
original itself loses the last character of `msgDialog` line 6.
`prologue.dat` has no final CRLF.

## Strings in code
`docs/re/code_strings.tsv`: 98 rows (binary, address, pointer count, kind, text). Kinds: `text` to translate, `wifi`
connection errors in overlay 0, `debug` log lines never drawn, `key` name-entry keys compared by code (text.md), `data` not
text. Strings follow each other without gaps, so English in place gets the Japanese byte length; longer needs moving. The eleven battlefield names at
`020bb698` in overlay 2 are 16-byte slots reached through one base pointer, so only the first has a reference.

## Elsewhere
- ROM banner: `タクティクスレイヤー` / `D3 PUBLISHER`, UTF-16, six language slots.
- `dwc/utility.bin`: Nintendo's own Wi-Fi setup program, the same in every game. Leave alone.
- `sound/sound_data.sdat`: music, effects and voice. No movies on the cartridge, so nothing needs subtitles.
