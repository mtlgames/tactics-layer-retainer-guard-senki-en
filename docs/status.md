# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Phase 1 (recon) passed 2026-12-23: `python -X utf8 -m pytest -q tests/test_recon.py`
  exits 0.
- **Done:**
  - Phase 0: repo, build, check, emulator. `tools/build.py` still copies the original image.
  - Phase 1: notes in `docs/re/` (index: `docs/re/README.md`). Text is plain Shift-JIS in named files, the scenarios are
    uncompressed bytecode with no byte offsets, and the dialogue box already draws half-width English. 469 graphics-text
    rows are listed, 424 of them to redraw. No earlier English patch turned up in three web searches.
- **Next, phase 2:** warp to any scenario, stage or menu from a cold boot. Leads:
  - `02027ae0` loads `scenario/scenario%03d.dat` by number; `020205d4` loads `data/stage/stage%03d.dat`.
  - `data/msg/chapter_title.dat` and `stagename.dat` give chapter and stage names to label the scenes.
  - `scenario000.dat` holds the "skip this story scene?" choice. L or R skips story scenes in the game itself.
  - `tools/routes/new_game.txt` goes from a cold boot to the prologue; then `--mash 20` for about 12,000 frames reaches the
    first battle. A scenario is parsed when it loads, so states taken after that keep the old text.
- **Engine work already known (phase 5):** the speaker name plate and the name entry take full-width letters only, 10 at
  most; unit names have 12 bytes, other names 16; message lines have 63 bytes including codes. See `docs/re/text.md`.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocks.
  - Title spelling: the game's own location cards write リティナ as "Litina", so in-game text will use Litina (D9). Should the
    repo and README title change from "Ritina Guard Senki" to "Litina Guard Senki" as well? Until answered they stay.
  - Not tried by hand: keyboard input in the emulator window (scripted input works). To check: open the DeSmuME.exe under
    `tools/desmume/`, load the ROM, press Start on the title.
