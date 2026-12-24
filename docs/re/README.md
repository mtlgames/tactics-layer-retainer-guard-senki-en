# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [text.md](text.md) | encoding, fonts, scenario bytecode, `@` codes, dialogue renderers, line limits | verified, guesses marked |
| [tables.md](tables.md) | text in `data/`, in code and in the banner, field widths | verified |
| [layout.md](layout.md) | ROM and RAM map, compression, free space | verified |
| [engine.md](engine.md) | what the translation adds: code block, proportional text, string pool, name plates, name entry, heap room, how boxes were measured | verified by `tests/test_engine.py` and the marker tour |
| [scenes.md](scenes.md) | scene manager, progress data, story, battle and save objects, how the warp works | verified by the warp's scene list, guesses marked |
| [graphics.md](graphics.md) | text drawn as graphics, how it was surveyed, format notes | survey complete, limits listed |
| [graphics.tsv](graphics.tsv) | the 469 graphics-text rows | reviewed renders |
| [code_strings.tsv](code_strings.tsv) | the 98 Japanese strings in ARM9 and overlays | verified by `tests/test_recon.py` |
