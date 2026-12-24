# Translator brief - Tactics Layer: Litina Guard Senki (Nintendo DS, 2009)

You translate part of the Japanese script into English for a fan patch. A school romcom about cosplay that is also a tactical RPG about
a war between worlds: banter, otaku jokes, and real grief. The hero is a second-year student with a rough mouth; the player names him.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next. Do all
translation yourself; do not dispatch subagents. Edit nothing in `tools/`, `script/`, `docs/` or `glossary.md`.
Read files over ~4 KB in parts (Read with offset/limit, about 60 rows of a batch at a time); a whole read of a big file comes back cut.

## Read first
1. `docs/style-reference.md` - character voices and approved example pairs. Match these voices.
2. `docs/synopsis.md` - plot, reveals, branches. Don't give a reveal away early.
3. `build/terms_<batch>.txt` - binding glossary rows for this batch (full table in `glossary.md` if you need more).

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>box<TAB>limit<TAB>Japanese`. Box is `message` for dialogue, `choice` for buttons, else a table or menu field. Limit is
lines x letters that fit, about. `[n]` is a line break: read the lines of an entry as one utterance. Ids are scenario_event_command:
lines are in story order, use the neighbours for context. Near-identical lines in a row are branches (see the synopsis).

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc or script)
`id<TAB>English`, every input id once, same order. Plain ASCII: straight quotes, `...`, `--`.
- **Don't write `[n]`** in dialogue and descriptions: the tool wraps the English to the box. Exceptions: `choice` and `staffrolldata.lines`
  keep the Japanese number of lines (one button or field each), and a stats line in a description must stay on its own line.
- **Dialogue: at most three lines, about 95 letters in all**, a name code `@un>` counting as 9. Tighten the wording, never the meaning.
- **Copy every code** (`@w30>`, `@s8>`, `@f0202>`, `@i29>`, `@id>`, `@un>`, `@tn>`, `%s`, `%d`) exactly once per use in the Japanese, at the point
  where the pause or change falls in the English. A broken code in the Japanese (one without its `>`) is dropped.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK. Edit the file; do not
rewrite it whole. Dry-run a line: `python -X utf8 tools/batches.py fit "text"`, or `fit "text" --id 001_01_013` for every check on it.

## Style
- Faithful: keep the information and the order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt wordplay so the joke
  still lands (no translator notes).
- Keep the speaker audible: the style reference names each one's Japanese markers and the English devices that carry them. Old men's
  じゃ/のう, rough ぜ/ねぇ/てめぇ, feminine かしら/わよ, whines and drawls must all turn into something.
- Names and terms exactly as in the glossary. Never abbreviate to fit. If a line can't fit without losing meaning, keep the
  meaning as far as it fits and report it as `LONG: id`.
- Honorifics are kept: -san, -chan, -kun, -sama, -senpai, -sensei, -nee, -neechan, as the Japanese has them. Western name order. Avoid
  `'s` right after a code where another wording is as good.
- Lines whose Japanese leaves out the subject: find it from the scene, don't default to "I" or "you".
- A typo in the original is translated as what was meant.

## Mistakes from earlier reviews
(added as batches progress)

## Consistency
For a recurring name or term not in the glossary, pick a form, use it consistently, and report it.

## Report (reply with only this)
Batches done and entry counts; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
