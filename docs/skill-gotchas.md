# Skill gotchas

Facts worth moving into the translate-retro-game skill. Each line names the reference file it belongs in.

- `platform-nds.md`: NCER banks can hold a VRAM transfer table (u32 offset at +12 of the CEBK payload). Tile numbers then
  count from each cell's own slice; without it every animation frame draws as scrambled tiles.
- `platform-nds.md`: NCBR (linear) with 1D mapping stores each sprite as its own w x h bitmap, not one wide picture.
- `platform-nds.md`: double-size affine OBJs in an NCER are placed by the corner of the doubled box: add half the size.
- `platform-nds.md`: `tools/nitro.py` in this repo draws NCGR/NCBR through NCER/NSCR to labelled sheets. `tiles.py sweep`
  has no cell support, so sprite lettering never read as words there.
- `platform-nds.md`: when each bytecode command is a C++ object with a parse method, running the game's own parsers in
  unicorn over every script gives exact argument lengths in minutes.
- `graphics.md` Survey: after the sweep, compare the image files on disk with the sheet index. A bad path filter had left
  out six banner files here.
- `emulator-qa.md`: a savestate can hold an already parsed script, so a text edit does not show until a cold boot.
- `setup.md`: Git Bash rewrites an argument like `/map/` into a Windows path. Leave out the leading slash.
