# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started. Phase 3 (identity build) passed 2026-12-23:
  `python -X utf8 -m pytest -q tests/test_identity.py tests/test_lz11.py` exits 0 (about 25 seconds).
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
- **Next, phase 4:** extract to `script/`. Layouts: `docs/re/text.md` (scenarios) and `docs/re/tables.md` (data files, code
  strings, banner). `tests/test_recon.py` already walks them all. Done when every string round-trips and the text ranges are covered.
- **Putting edits in:** `repack.repack(orig, files={name: bytes}, code={"arm9": bytes})` in `tools/build.py` compresses what needs it.
  Code modules keep their length. All edits together may add 309 KB before the cartridge is full (`docs/re/layout.md`).
- **For phase 5 and later:**
  - The speaker name plate and the name entry take full-width letters only, 10 at most; unit names have 12 bytes, other names 16;
    message lines have 63 bytes including codes. See `docs/re/text.md`.
  - Master tables and scripts are parsed into RAM: changed text needs a cold boot, never an old state.
  - Battle scripts load only in their own battle, so the viewer types them into the box of `battle_01`: right for width, but
    portraits and `@` timing are those of that box. Check a few in their real battle.
  - `view.py --file` is the quickest way to try English wrapping before the build can insert text.
- **Not reachable in one console:** the wireless battle (scene 10) stays black without a partner, and the Wi-Fi shop stops at its
  connect prompt. Their text must be checked from the files.
- **Open bugs:** none.
- **Waiting on the user:** nothing blocks.
  - Title spelling: the game's own location cards write リティナ as "Litina", so in-game text will use Litina (D9). Should the
    repo and README title change from "Ritina Guard Senki" to "Litina Guard Senki" as well? Until answered they stay.
  - Not tried by hand: keyboard input in the emulator window (scripted input works). To check: open the DeSmuME.exe under
    `tools/desmume/`, load the ROM, press Start on the title.
