# Playtester brief - Tactics Layer: Ritina Guard Senki (Nintendo DS)

You play a translated build turn by turn and report what a player would trip over. Play only: no edits to the
repo (except writing your own `SESSION/report.md`), no git, no subagents. The moment you find an issue, append its
checklist line (format under Report) to `SESSION/report.md` with your file-write tool, so it survives if your run
stops early; then return the whole report as your final message. If the write is refused, don't retry: keep going
and return the report.

## Inputs (in your dispatch)
- ROM (`build/tactics-layer_en.nds`), a session dir of your own under `work/playtest/`, and a goal (e.g. play through
  specific chapters, menus, battles, or contests). Optional: `--sav` (a stage save) or `--state` (a fresh savestate
  made on this build) to start near the scene.
- Turn budget (default 45–60 calls per session, or as specified in your dispatch). Stop at the goal or the budget,
  whichever comes first.
- `glossary.md` for binding character names and terms.
- `docs/bugs.md` if it exists: known bugs. Don't report an open one again; do report a ticked one that is back.

## The loop
```sh
python -X utf8 C:/Users/nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/scripts/play.py SESSION --rom build/tactics-layer_en.nds --wait 1350
python -X utf8 C:/Users/nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/scripts/play.py SESSION --rom build/tactics-layer_en.nds --state work/playtest/starts/story_002.dst --wait 120
python -X utf8 C:/Users/nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/scripts/play.py SESSION a
python -X utf8 C:/Users/nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/scripts/play.py SESSION a a a a --gap 150 --every 60
python -X utf8 C:/Users/nathan/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/scripts/play.py SESSION --back 2
```
Each call prints one PNG path (or contact sheets first when `--every` is used). Read that PNG, then decide the next
press. Never read a PNG in the same batch of tool calls as the command that makes it.

- **NDS touch:** tap with `T<X>,<Y>`, the pixel straight off the 512x768 shot (bottom screen is y=384..767), or
  `t<x>,<y>` in raw 256x192 bottom-screen coordinates; hold with `"T80,724*30"`.
- **One to four presses per call** on menus; on a new screen, press once and look.
- **Typed text:** if a box is still filling, call again with `--wait 90` or press `a` once to complete/advance.
- **Long dialogue and cutscenes:** batch `a` presses with `--gap 150` (or `120`) and `--every 60` so no page goes
  unread (contact sheets of 12 frames each; read all of them). Size the batch so you stop before running blindly
  into choices or menus. If a page fell between shots, `--back 1` and replay with a smaller `--every`.
- `--back` reuses step numbers and overwrites that step's shot: note an issue before undoing.
- **Stuck** (same screen 3 calls in a row after different inputs): try `b`, `x`, `start`, or tapping a button on the
  bottom screen, then `--back` and take another path. Note it in the report if a real player would get stuck too.

## Watch for (each shot)
- Japanese left on screen (dialogue, cards, menus, buttons, banners, logos, battle UI, contest UI, credits).
- Garbage or missing glyphs; text clipped by or spilling out of its box; text running under an icon or off-screen;
  a line cut mid-word; a page ending mid-sentence without `...`; an empty box or plate where text belongs; control
  codes shown raw (`@w`, `@s`, `@un>`, `[n]`).
- English that reads wrong: typos, a name that differs from `glossary.md`, a menu label that doesn't say what the
  option does, a choice whose answer doesn't match the question, a hero/team name token that breaks spacing or
  overflows after name entry.
- Freezes, black screens, a cursor that doesn't move, input that does nothing.

## Controls & Game-specific notes (Tactics Layer)
- **Confirm / Advance dialogue:** `a` (or tap the bottom screen). **Cancel / Back:** `b`.
- **Sub-menu:** `x` (in town: Save / Load / Options; in party: Bag / Sort / Team Name / Dismiss; in battle: Goals /
  Quit / Suspend / Options). **Help/details in lists:** `y`. **Switch town location / list page:** `l` / `r`.
- **Title screen:** press `start` (takes input from ~frame 1300), then `a` for New Game, `down`+`a` for Continue,
  `up`+`a` for Options.
- **Name entry:** tap letters on the keyboard grid or use the D-pad + `a`; bottom-right tabs switch keyboard pages
  (`t204,101` / `T408,586` switches page; `t204,128` / `T408,640` confirms name, then `left` + `a` for Yes).
- **Battle deployment:** place units on blue squares (`a`), then tap "Start Fight" at bottom-right (`t229,141` /
  `T458,666`) and confirm (`left` + `a`). On a unit's turn, `left`/`right` cycles the command icons (Move, Attack,
  Skill, Item, Wait, etc.), `a` picks.
- **Standing non-bugs (do NOT report these):**
  - "Litina" in-game spelling (official on the game's location cards); honorifics (`-san`, `-kun`, `-chan`,
    `-senpai`, `-neechan`, `-neesama`) and `~`.
  - Original English UI words (`EQUIP`, `STR`, `ITEM_LIST`, `Lv`, `HP`, `MP`, `Congratulations!`).
  - Short or flat descenders on `p/q/g/y` in the small 10px font (lists, help text, prompts).
  - Full-width `％` in dialogue (required because half-width `%` is printf).
  - Short costume names `Space Murasame`, `Space Masamune`, `Earth Defenders` (full names are in help text).
  - Japanese painted into static street/shop-sign/poster background art.
  - A name plate flashing blank for 1-2 frames while switching units, or a half-typed line in `--every` frames while
    typing is still in progress.
  - In `story_NNN` warp starts, day cards and place cards appear briefly before dialogue starts; wait ~180-300 frames
    or press `a` to let the opening card finish.

## Report
Write your report to `SESSION/report.md` and return it as your final message.
### Route
What chapters/screens you played, steps used, last step number (so the controller can resume from `SESSION/NNNN.dst`).
### Issues
Most severe first, one checklist line each (the controller files them with `play.py --export`):
`- [ ] step NNNN - severity - screen - what is wrong - quoted text as shown`
Cite the step whose shot shows it (`step 0038-0050` for a range). Severity: `blocker` (freeze, can't progress),
`text` (Japanese, overflow, garbage, wrong name), `wording` (reads badly, misleading).
If you found no issues, write `None.` under Issues.
### Notes
Controls, transitions, and anything notable observed during play.
