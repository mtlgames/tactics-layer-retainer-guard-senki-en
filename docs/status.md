# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Phase 5 (engine and marker build) passed 2026-12-24:
  `python -X utf8 tools/textboxes.py` exits 0 (a few seconds). It needs the shots in `work/qa/shots/`; when they are gone,
  `tools/debug/marker.py` and `tools/debug/boxshots.py` make them again (about a minute).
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
  - Phase 4: `tools/script.py` extracts the strings to `script/` (22,321 in 180 JSON files), speakers included, and `tools/build.py` puts
    every filled `en` back. All strings written back as their own translation give the original image. The coverage tests fail on
    any string left out of `scenario/`, `data/` or code; the other files were scanned once and hold only pixel noise.
  - Phase 5: English draws in proportional letters everywhere, name plates and name entry included; lines too long for their field
    go to a string pool (`asm/hooks.s`, `tools/engine.py`, `tools/nftr.py`; notes in `docs/re/engine.md`). 78 boxes are measured
    in `docs/boxes.tsv`. In the marker ROM 75 menu scenes ran without a freeze and every screen showed its tags. 1,170
    developer's labels and one unused file left the script.
- **Next, phase 6:**
  1. Fit `tools/batches.py` from the skill: one entry per line (`script.dump`), `[n]` as the line break, `@..>` codes and `%s` as
     tokens, `textboxes.problems()` for the widths (they are pixels, not cells).
  2. Fill `glossary.md` (names from `namelist`, `Playdata_Chara`, `contestcharadata`, `enemydata`), then translate in batches.
  3. Redraw the 424 graphics-text rows (`docs/re/graphics.tsv`), the keyboards of the name entry among them: until then typing by
     the picture gives other letters.
- **Putting edits in:** longer files are fine, up to 309 KB in all (`docs/re/layout.md`): the 947 KB of dialogue may grow by about
  a third. The build stops with an error when the image is too big. `script.edits` names every line that does not fit.
- **For phase 6 and later:**
  - A dialogue line has 192 px (about 36 letters) and 63 bytes including codes, three lines a box. Messages and format strings
    cannot use the pool.
  - Boxes read from the code only, never seen on screen: the notes in `docs/boxes.tsv` say "read from the code".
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
