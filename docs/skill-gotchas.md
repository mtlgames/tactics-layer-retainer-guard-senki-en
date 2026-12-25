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
- `emulator-qa.md` Debug tool: `KEYS` is a global of `emu.py`'s Lua driver; a warp variable of that name breaks it ("bad
  argument #1 to 'pairs'"). Name it something else (`PRESS` here).
- `emulator-qa.md` Debug tool: `L.dump_ram` on the last frame, or on a frame that also takes a shot, ends in a Lua error.
- `emulator-qa.md` Debug tool: a string viewer that logs "line drawn" can still show a black screen (the event expects a scene
  around it). Take a shot every so often and fail the block when the box area is blank.
- `emulator-qa.md` Debug tool: check that the viewer's ids belong to the scenario asked for. A set-up event here jumped to
  another scenario inside the loader, and the viewer drew that one's lines without an error.
- `emulator-qa.md` Debug tool: pick scene flags from two runs. Contests draw entrants at random, and a flag from one run failed.
- `emulator-qa.md` Debug tool: to find a scene's flag, dump RAM at the end of every scene and take the still words that no
  other scene of the kind shares (`tools/debug/flags.py`): 68 menus in minutes, no disassembly.
- `emulator-qa.md` Saves: when the save is bit-packed under a CRC, poke the running game and let it save.
- `platform-nds.md`: a blank `--sav` must have the chip's real size (8 KB here). At 256 KB the game rejects its own save.
- `platform-nds.md` Compression: a retail LZ11 file came back byte-exact with: longest match, farthest on ties, distance 2 to 4096,
  length to 0x10110, zero padding to 4 (3,078 of 3,078 files; `tools/lz11.py`, `bytes.find`, no C needed).
- `platform-nds.md` Compression: ndspy's `codeCompression.compress` is not always byte-exact. It cuts at the best saving; the
  original cuts after the first token where the unwritten data is shorter than the unread stream (`tools/blz.py`).
- `platform-nds.md`: `ndsrom.py` proves only the image layer. Recompress every file and module too, and boot an image whose
  files have all moved: both catch bugs before any English exists.
- `setup.md`: Git Bash rewrites an argument like `/map/` into a Windows path. Leave out the leading slash.
- `pipeline.md` Extract: blank every extracted span, then search the rest for two double-byte characters in a row or a lone one
  padded like a field. A search for three kana had missed 枯れ木, 王座 and a whole table of placed objects in the stage files.
- `pipeline.md` Extract: a listed string with many references can be the first cell of a table reached by index (a name-entry
  keyboard here). Look at what follows it before calling it one string.
- `platform-nds.md`: a name plate that loads one picture file per character freezes on a character without a file. Try one
  English name in every plate early, and make the inserter refuse the others.
- `emulator-qa.md`: two DeSmuME runs of one ROM differ frame by frame, so equal shots are no proof that a string is unused.
  Run the original twice as a control and look for marker names instead.
- `platform-nds.md`: DeSmuME's exec hooks miss calls on the JIT core. Run hook scripts with `emu.py --debugger` (about ten times
  slower), and plain tours without it.
- `platform-nds.md`: formatted strings live on the stack in DTCM (`027exxxx`), so a string logger must not accept main RAM only.
- `pipeline.md` Marker: the SDK's text canvas has one low-level draw function. One hook there logs place, alignment and text of every
  string, which gives the box list faster than reading shots.
- `pipeline.md` Marker: a window that needs a second console, progress or a broken save opens by forcing one register at its jump
  table (`tools/debug/force.lua`).
- `pipeline.md` Marker: a marker with every line full can be bigger than the cartridge. Fill one dialogue in four.
- `emulator-qa.md`: several projects may run emulators on one machine. Cap workers at half the cores, and tests that load the ROM
  at six: fifteen at once ended in MemoryError. Better: size the pool by the free memory (`tools/check.py`).
- `translation.md` Batches: `batches.py check` passes when a finished batch was never merged (137 lines had no English); only
  `lint` fails on empty English. Use `lint`, not `check`, as the phase 6 gate.
- `translation.md` Review: name the review files of a second wave apart from the first (t001.., b001..), and compare the ids of the
  reports with the script: 3,800 table lines had a translation and no review.
- `translation.md` Batches: `merge()` copies a changed line to every entry with the same Japanese and the same old English. Short
  words differ by context (金: Friday, blond): put every such id in the fix with its own English.
- `translation.md` Story pass: a chapter changed by its own Minor fixes loses its verdict; `tools/review.py fixed` writes it again,
  if nothing but the reported lines and punctuation differs from the text the report judged.
- `translation.md` Review: reviewers name several ids in one bullet ("X (same text in 010, 011)", "X, 092, 094") or in prose. A
  parser of `id |` lines drops those without a word: 12 Important strings got past the gate. Fail on every line it cannot read.
- `translation.md` Story pass: `qa_gate.py` keeps a verdict's date by its content (`verdicts/.mtimes`), so the same words written again
  after a text change count as the old verdict. Put a hash of the chapter in the verdict.
- `graphics.md`: `tools/letter.py` pictures in `gfx/art/` hold only the changed pixels; look at `work/gfx/art/en/` for the whole picture.
- `emulator-qa.md`: job labels become folders. "ABC" and "abc" are one folder on Windows, and one run's shots replace the other's.
- `emulator-qa.md`: DeSmuME with a Lua script attached draws every frame. Warp with the script, save a state, go on from the state
  without a script: fifteen times faster.
- `emulator-qa.md`: a job's timeout has to allow for the wait for an emulator slot, or `pool.py` kills jobs that never started.
- `emulator-qa.md`: English beside Japanese at 1x is unreadable for a reviewer. Put it over the Japanese frame at 2x.
- `emulator-qa.md`: do not hash the tool itself into its resume key, nor the string pool's address: every edit re-shoots all.
- `emulator-qa.md`: run long tours on a copy of the ROM or build to another path meanwhile; they read the file all the time.
- `platform-nds.md`: list readers cut at the size their caller gives, not at the field's; collect those sizes from the code.
- `platform-nds.md`: dialogue may pass through printf (a `%` eats letters), and a name code that grows can overflow the line buffer
  and hang the game. Check line length with the longest name that can be entered.
- `platform-nds.md`: sprites drawn at 75 % lose every fourth row and column: one-pixel strokes vanish.
- `platform-nds.md`: a name plate can have room on the screen and none in VRAM: the next sprite's tiles start behind it.
- `pipeline.md` Extract: names that look like developers' labels in map files can be drawn after all, by a goal text's `%s`.
- `platform-nds.md`: fit the rows and columns a scaled sprite drops to a real shot, pixel by pixel; a formula was off by one (20, not 19).
- `pipeline.md` Release: put `--force` in `docs/status.json`'s phase 9 check (`tools/release.py --version X.Y --force`) so a harness re-running the check after a passing release does not fail on existing files in `release/`.
- `emulator-qa.md` Visual QA: keep all visual-QA sheets under one top-level `work/qa/manifest.tsv` + `work/qa/verdicts/` (not split subdirs like `work/qa/{dlg,tour,tables}/manifest.tsv`), or `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` fails with `manifest empty`.
