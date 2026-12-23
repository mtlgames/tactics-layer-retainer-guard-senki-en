# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Phase 4 (extract) passed 2026-12-24:
  `python -X utf8 -m pytest -q tests/test_script.py` exits 0 (about 20 seconds).
- **Done:**
  - Phase 0: repo, build, check, emulator.
  - Phase 1: notes in `docs/re/` (index: `docs/re/README.md`). Text is plain Shift-JIS in named files, the scenarios are
    uncompressed bytecode with no byte offsets, and the dialogue box already draws half-width English. 469 graphics-text
    rows are listed, 424 of them to redraw. No earlier English patch turned up in three web searches.
  - Phase 2: any scene from a cold boot. `docs/re/scenes.md` explains the game's scene and progress objects.
    - `tools/debug/warp.lua`: 280 proven scenes in `scenes.tsv` (73 menus and battle screens, all story scenarios with a scene of
      their own, 72 stages, 29 contests). Cheats: `ALL`, `GOD`, `WEAK`, `WIN`, `LOSE`, `EXP`, `SETVARS`, `POKE`.
    - `tools/debug/view.py`: any of the 18,509 script lines, or your own text (`--file`), in the game's box.
    - `tools/debug/save.py`: edited saves, written by the game itself. `--cases` makes the four stress saves.
    - `tools/debug/explore.py`: many warps from a job file into one picture. `flags.py`, `scene_list.py`: rebuild the scene list.
    - `tools/debug/check.py` proves all of it (about 7 minutes).
  - Phase 3: `tools/build.py` unpacks and repacks the image, byte-identical. All 3,078 LZ11 files, ARM9 and the three overlays
    also recompress byte for byte (`tools/lz11.py`, `tools/blz.py`). Files may grow and move: 56 debug scenes ran on an image
    with every file moved.
  - Phase 4: `tools/script.py` extracts 23,510 strings to `script/` (184 JSON files), speakers included, and `tools/build.py` puts
    every filled `en` back. All strings written back as their own translation give the original image. The coverage tests fail on
    any string left out of `scenario/`, `data/` or code; the other files were scanned once and hold only pixel noise.
- **Next, phase 5:** decide on the font and wider names, then a marker build: `build.build(orig, {id: text})` takes any text per
  id, so markers need no change to `script/`. Measure a box for each `box` value (58) and set the width gate. Then fit
  `tools/batches.py` from the skill: one entry per line (`script.dump`), `[n]` as the line break, `@..>` codes and `%s` as tokens.
- **Putting edits in:** longer files are fine, up to 309 KB in all (`docs/re/layout.md`). Code strings and table fields keep
  their size; `script.edits` names every line that does not fit.
- **For phase 5 and later:**
  - The speaker plate, the battle's name plate (`enemydata`, 6 letters) and the name entry take full-width letters only. Any
    character without a picture freezes the battle, so the build refuses it. Full English names need new plate code.
  - Unit names have 12 bytes, other names 16; message lines have 63 bytes including codes. See `docs/re/text.md`.
  - 1,321 names (`stage`, `characterdata`, `objectdata`, `namelist_enemy`) may never be drawn: see `docs/re/tables.md`, and let the
    marker build decide before translating them.
  - Master tables and scripts are parsed into RAM: changed text needs a cold boot, never an old state.
  - Battle scripts load only in their own battle, so the viewer types them into the box of `battle_01`: right for width, but
    portraits and `@` timing are those of that box. Check a few in their real battle.
  - `view.py --file` is the quickest way to try English wrapping without a build.
- **Not reachable in one console:** the wireless battle (scene 10) stays black without a partner, and the Wi-Fi shop stops at its
  connect prompt. Their text must be checked from the files.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocks.
  - Title spelling: the game's own location cards write リティナ as "Litina", so in-game text will use Litina (D9). Should the
    repo and README title change from "Ritina Guard Senki" to "Litina Guard Senki" as well? Until answered they stay.
  - Not tried by hand: keyboard input in the emulator window (scripted input works). To check: open the DeSmuME.exe under
    `tools/desmume/`, load the ROM, press Start on the title.
