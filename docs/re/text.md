# Text: encoding, scenario files, control codes, renderers

`tests/test_recon.py` holds the verified claims below against the dump. Code addresses are RAM addresses in the original;
read them with `python -X utf8 tools/unpack.py`, then `tools/armdis.py`.

## Encoding (verified: poked lines drawn after a cold boot)
Plain Shift-JIS (cp932), NUL-terminated. Half-width ASCII is one byte and the dialogue box already draws it.

Poke test: three lines of `scenario001.dat` overwritten in the image with ASCII, `tools/routes/new_game.txt` from a cold
boot. `ABCDEFGHIJKLMNOPQRSTUVWXYZ` and `iiiiWWWW .,!? "quote" ok` came out legible at a fixed 6 px pitch. From a savestate
the edit did not show: a scenario is parsed into RAM when it loads, so text edits need a cold boot (or a state from before
the load).

## Fonts
`font/Font12.NFTR` (dialogue, 11x11 cell, 1 bpp, 2205 glyphs) and `font/Font10.NFTR` (9x9 cell, 1 bpp, 1642 glyphs).
Shift-JIS codes; CMAP types 0, 1 and 2. Both hold 88 single-byte glyphs: ASCII without `# $ & ^ { | } ~` and the backtick.
Stored advance: ASCII 6 (Font12) and 5 (Font10) for every letter, full-width 12 and 10. (verified: parsed.)

## Scenario files `scenario/scenario000..193.dat` (verified: all 194 parse to their last byte)
18,433 messages, 76 choices, about 360,000 Japanese characters: nearly all of the script. Stored uncompressed.

    u8 unused, u16 BE event count (max 64)
    event:   6 header bytes (trigger type first), u16 BE command count (max 0x300), commands
    command: u8 opcode, arguments (fixed length per opcode: tools/tables.py ARGS)

- `01` message: three NUL-terminated lines, then 3 bytes. Always three strings, empty ones included.
- `02` choice: five times (NUL-terminated text, u16 BE target). The target is a **command number inside the event**, so
  lines can change length freely. Unused options are empty strings.
- Loader `02027ae0`, event parser `02027894`, opcode factory `02026648` (0x00-0x65), runner `02027944`. Each command is an
  object: vtable +8 parses its arguments, +0x20 runs it. The raw file is freed after parsing, so nothing can hold a byte
  offset into it. The lengths in ARGS came from running those parsers over all files in an emulated CPU.
- `04` names the speaker of the messages after it: its last two bytes are a line number of `namelist.dat` (1 = the hero).
  Every message has one before it in its event. (verified: played `story_003_01`; the plate changed as the files say. The
  viewer does not run `04`, so its name plate stays on the first speaker.)

**Limits:** `01` copies each line into a 64-byte buffer (`0202cbac`), codes included: 63 bytes at most. `02` copies each
option with a limit of 0x22 bytes (`0202b7c8`). A longer line needs a code change. The names count at their full length: a
line that passes 63 bytes with an eight-letter hero in it hangs the game (verified). The copy goes through printf, so a
half-width `%` eats what follows ("30% of" reads "300f"): write the full-width ％. `tools/script.py` refuses both.

## Codes inside messages (verified: strings at `0206fbcb`, handlers in `020551b4` and `02055684`)
Every code ends with `>`. Counts are uses in the 18,433 messages.

| Code | Meaning | Uses |
|---|---|---|
| `@wN>` | wait N frames | 2170 |
| `@un>` | hero's name (entered by the player) | 1825 |
| `@iN>` | emotion mark by the portrait: N is the number of the file in `gra/mes_efe` (verified) | 1018 |
| `@fNNNN>` | change a portrait: two 2-digit numbers (`@f0200>`) | 989 |
| `@sN>` | text speed, an index into a table | 618 |
| `@id>` | see `@iN>`; no number | 296 |
| `@cN>` | text colour, `@c0>` back to normal | 24 |
| `@tn>` | team name | 2 |
| `@seN>` | sound effect | 0 |

The shipped script has a few broken codes (`@w30@s7>`, `@s9` without `>`, `@id@f0403>`, `@if0101>`). The game skips to the
next `>`, so text between them vanishes in the original too: keep them out of the English, don't copy them.

## Renderers
| Address | Draws | Rule |
|---|---|---|
| `02054660` | dialogue, letter by letter | x = 0x38 + bytes x 6, y = 0x7f + line x 14 |
| `02055684` | the same box at once (skip) | same positions |
| `02051a34` | another typed box, three lines (guess: help or options text) | x = 0x6c + bytes x 6 |
| `020258ac` | speaker name plate | one sprite per 2 bytes from `gra/font/name/font<hex>.NCGR`, 10 at most |
| `02028d74` | numbers and stat labels | sprite cells; `hp sp str vit int men dex agi mov jmp sex cut wic hel`, A-Z, 0-9 |

The dialogue renderers multiply a **byte count** by 6 and ignore the font's advance. A box line is 192 px: 16 full-width
or 32 half-width characters. A proportional font means changing that arithmetic in both dialogue functions.

This section is the original game. The translation changes both the arithmetic and the plates: [engine.md](engine.md).

**Name plate:** full-width characters only, and only the 244 that have a picture (kana, A-Z, a-z, 0-9, I-X, a few signs;
full-width space is skipped). A name longer than 10 letters, or half-width text, needs a code change. The battle's status
plate works the same way, for `enemydata` names, the player's own units included. There a character without a picture
**freezes the battle** (verified: `enemydata_001` as `Lisa` and as 魚人 froze `fight_deploy`, `Ｌｉｓａ` drew), so
`tools/script.py` refuses one. The same limit applies to the name-entry screen, whose keyboards are pictures (`bg/hiragana`, `katakana`, `eisuu_large`, `eisuu_small`) over the key
table at `0205c858`: 8 pages of 66 keys, 7 bytes each (three pages of hiragana, three of katakana, capitals, small letters).
The keys `大文字`, `小文字`, `空白`, `゛`, `゜` and the blank are compared (`02016b18`) with the strings at `0206f7c0`, so a
change must be made in both places. The sorted characters around `0205d900`-`0206a600` are a Unicode to Shift-JIS table.

All other text (lists, help lines, prologue, staff roll) goes through the SDK's text canvas at `02037bc0` (verified: every
string of the marker tour was logged there). Its place on the screen: `docs/boxes.tsv`.
