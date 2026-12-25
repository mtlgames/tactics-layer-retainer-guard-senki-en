# Emulator QA: how every screen and line gets looked at

`python -X utf8 tools/qa.py` judges the build from what is in `work/qa/` (about a minute). To fill it on a new build:

| Step | Shows | Time |
|---|---|---|
| `tools/debug/view.py all --out work/qa/dlg --sheet --check --resume --workers 4` | every message and answer, in the game's box, 30 a sheet; `--check` compares letters with the font | 1-2 h for all |
| `tools/debug/view.py contest --out work/qa/contest --sheet --check --resume` | what is said in contests, in the same box | minutes |
| `tools/debug/cycle.py names skills effects` | enemy and contestant names on their plate, skills in the battle list, the details line of skills | 20 min |
| `tools/debug/swap.py` | messages of rare moments: dialogs, shopkeepers, goals, save and Wi-Fi messages, episode titles | 30 min |
| `tools/tour.py` | every scene of `scenes.tsv` and `tour.txt`, the English frame over the original's | 1 h |
| `tools/tour.py --log` | the same scenes on the slow core, with a log of every string drawn, for `tools/cover.py` | 1-2 h |
| `tools/qa.py --init`, then the skill's `qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts` and `vqa.py` with `docs/visual-qa-brief.md` | a reviewer's verdict on each sheet (`work/qa/manifest.tsv` + `work/qa/verdicts/`) | |

- Start the long ones detached: the machine's ten emulator slots are shared with other projects.
- Each tool skips what is still valid. Dialogue depends on its own lines, the fonts, the plates' names and our code, not on the
  string pool. The tour depends on the whole ROM; a sheet whose pixels stay the same keeps its verdict.
- While they run, build somewhere else (`tools/build.py work/tmp/next.nds`): they read `build/` all the time.
- `cover.py --by-box` lists the lines nothing has shown yet. A line that no console can show goes to `docs/text_unshown.tsv`.
- `centre.py` measures answers, dialogs, goals and page names with the skill's `inkbox.py`.

## What this found that the text checks could not
- `0201dc78` cuts list lines at a size each caller sets. Two dialogs, one stage name, five episode titles and five judge lines lost
  their end. `LIST_BYTES` in `tools/script.py` now holds the sizes.
- The name plate's slanted edge begins at 100 px, not 110: six long names ran into it.
- A half-width `%` in dialogue goes through printf, and a line over 63 bytes with the longest hero's name hangs the game.
- Stage goals draw the names of units from the stage files, which looked like developers' labels.
- On the unit data page a name of seven sprites wrote into the job icon's tiles.
- One-pixel strokes vanish on a button that is drawn at three quarters of its size.
- An emotion mark covers the first letter of a line.
- A line nobody has seen may only need another way in: two places of the town, the page of a unit not met yet, enemies' weapons and
  the help of the battle results all turned up once their variable or key was found. Look in the code before waiving one.
- A black or blank tile next to a good original can be the clock: run the scene again before looking for a bug.
