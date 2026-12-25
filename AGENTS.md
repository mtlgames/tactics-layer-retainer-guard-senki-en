# Tactics Layer: Ritina Guard Senki (Nintendo DS) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `python tools/skill.py` prints its folder). Read its SKILL.md before ROM, text or QA work. `"$(python tools/skill.py)"` works in bash and PowerShell; never paste a `plugins/cache/<hash>` path.

## Commands (run from repo root)
- Fresh clone: `git config core.hooksPath tools/hooks`; `pip install ndspy keystone-engine unicorn capstone pillow pytest`; `python -X utf8 "$(python tools/skill.py)/scripts/fetch_emu.py" desmume` (same for `xdelta3`)
- Build:    `python -X utf8 tools/build.py`        -> build/tactics-layer_en.nds (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests, lint, boxes, polish list, only our files changed; the pre-commit hook runs this)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/tactics-layer_en.nds --out work/qa/smoke --route tools/routes/boot.txt --smoke`
- Read the ROM: `python -X utf8 tools/unpack.py` -> work/unpack; then `tools/armdis.py` (code, xrefs), `tools/nitro.py sheets` (pictures)
- Setup:    `python -X utf8 tools/setup_check.py`  (build + skill doctor + guard + smoke)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/tactics-layer_en.nds --out work/qa/warp --script tools/debug/warp.lua --var "SCENE=[[battle_03]]" --frames 1500 --sheet --shot-every 150` (any scene of `tools/debug/scenes.tsv`; options in the script's header; never ask the user to play to a scene)
- Viewer:   `python -X utf8 tools/debug/view.py 005_01_068` (any line in the game's own box; scenario numbers, `contest`, `all`, or `--file my.tsv`; `--sheet`, `--check`, never `--out work/qa/dlg` for single lines)
- QA:       `python -X utf8 tools/qa.py` judges the shots and verdicts there are; which tool shoots what (`tools/tour.py`, `cycle.py`, `swap.py`, `cover.py`): `docs/qa.md`
- Boxes:    `python -X utf8 tools/textboxes.py` (every line fits its box, `docs/boxes.tsv`); shots again: `tools/debug/marker.py`, then `tools/debug/boxshots.py`; who draws what where: `tools/debug/drawlog.py JOBS.txt`
- Text edits: `python -X utf8 tools/batches.py fix FILE.tsv [--dry]` (`id<TAB>English`, wraps and checks; build after it: `%` lines have a 40-byte limit only the build knows). Reviews: `tools/review.py batches|story|fixed|check`
- Pictures: `tools/gfx.py` (words on buttons, `gfx/labels.tsv`), `tools/letter.py` and `tools/logos.py` (drawn pictures, `gfx/art/`); how: `docs/re/graphics.md`
- Saves:    `python -X utf8 tools/debug/save.py NAME --all --money 99999999` (edited save, written by the game itself)
- Debug tool check: `python -X utf8 tools/debug/check.py` (every scene, saves, viewer sample; run after engine changes)
- Release:  `python -X utf8 tools/release.py --version X.Y` (added in phase 9; patch + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Tactics Layer - Retainer Guard Senki (JP)(Caravan).nds` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Emulator: this repo's own copy in `tools/desmume/` (DeSmuME QA fork, latest release, installed one in `tools/desmume/SOURCE.txt`, https://github.com/mtlgames/desmume/releases; gitignored; default settings work). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/**/*.json` (one entry per line; only `en` is ours; format and re-extraction: header of `tools/script.py`). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Run `emu.py --selfcheck` with `--frames 1800` (the default 900 is untested here). The title takes Start from frame 1300 at the latest.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
