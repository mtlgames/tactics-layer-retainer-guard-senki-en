# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: not started. Phase 8 (QA in the emulator) passed 2026-12-25: `python -X utf8 tools/qa.py` exits 0
  (9/9 parts passed). The phase 6 check (`tools/review.py check`) reads the review reports and verdicts in `work/` (not in git);
  a clone without them has to run `tools/review.py batches` and `story` again. After any text change run `tools/review.py fixed`,
  and `story CHAPTER` for the chapters it names: chapters 24 and 25 hold all tables and take the longest.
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
    The shots behind `textboxes.py` are in `work/qa/shots/`; `tools/debug/marker.py` and `boxshots.py` make them again.
  - Phase 6: all 22,321 lines have English, reviewed in 31 batch groups and 25 story chapters by the review agent. Every Critical,
    Important and Minor finding is applied or waived (`docs/polish.md` is fully ticked). All 424 graphics rows are redrawn and
    go in through the build (`docs/re/graphics.md`). The outside review of 2026-12-24 found 12 Important strings the report parser had
    dropped and two cards at odds with the map: fixed, and `review.py` now fails on any line it cannot read. Chapters 20 and 22
    to 25 were reviewed again: no Critical or Important. Seen in the built game: title, menus, name entry (all three keyboard pages
    type what they show), calendar, one location card, town, party, battle, three contests. The rest is for the phase 8 tour.
  - Phase 7: `tools/check.py` runs the tests, `batches.py lint`, `textboxes.py` and the polish list at once (about 40 seconds).
    `tests/test_changes.py` compares the built image with the original: only the files we edit differ and all of them do, code
    changes only at listed places, every string reads back as its English, no Japanese is left in them. The costume name in the
    status header no longer runs under its icon (`docs/re/engine.md`; seen in party, battle and contest). "Actions Left" is
    right with its number (variable 117). The three short costume names stay (D21).
  - Phase 8: `tools/qa.py` judges the shots, sheets and verdicts of the current build (about a minute; they are in `work/`, not in
    git). All 18,509 dialogue and 635 contest lines were shot and stand in their box letter by letter, 871 screen runs passed
    (English beside the original, four stress saves included), every enemy, skill, effect, episode title and message was shown
    (`cycle.py`, `swap.py`). `cover.py`: 22,272 strings seen, 41 waived, never seen on a screen
    (`docs/text_unshown.tsv`): 30 full names of units in the play data for which no screen was found (the short names are shown;
    not proven that none exists), the rest unlisted contests, an empty battle record, the console's own menu title and "Ma". How to run it
    all again after a change: `docs/qa.md` (about an hour and a half, plus the review of the sheets that changed).
- **Next, phase 9** (skill: `references/pipeline.md` §Release): `tools/release.py` from the skill's `assets/release.py`, the agent
  playtest of every chapter (`references/emulator-qa.md` §Agent playtest), README with the ROM hashes, then the verified zip.
  Do not publish it. A text change after this point needs `review.py fixed` and new shots: collect the fixes, then shoot once.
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
- **Open bugs:** none known.
- **Waiting on the user:** nothing blocks.
  - Title spelling: the game's own location cards write リティナ as "Litina", so in-game text will use Litina (D9). Should the
    repo and README title change from "Ritina Guard Senki" to "Litina Guard Senki" as well? Until answered they stay.
  - Not tried by hand: keyboard input in the emulator window (scripted input works). To check: open the DeSmuME.exe under
    `tools/desmume/`, load the ROM, press Start on the title.
