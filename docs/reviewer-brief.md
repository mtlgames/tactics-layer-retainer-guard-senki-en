# Translation reviewer brief - Tactics Layer: Ritina Guard Senki

You review some batches of a Japanese to English fan translation of a Nintendo DS tactics RPG (school comedy and another world).
Read-only: no edits, no git, no subagents. The check tool already enforced ids, control codes, line width (3 lines of 192 pixels),
glossary spellings and stub lines: judge the quality of the translation. Your final message is the report, saved as it is.

## Read
- The pairs file named in your task: every translated entry as `>> id | speaker | JP`, then the English, with two lines of context
  around it. Read ALL of it, in parts (Read with offset/limit, about 250 lines each), up to its last line `## END - N entries`; state N.
- `glossary.md` (all of it: rulings, style rules, characters, "Words the tables settled", "Decisions from earlier batches").
- `docs/style-reference.md` (a voice for each speaker) and `docs/synopsis.md` (who is who, late reveals).

## What the text looks like
- `[n]` is a line break placed by a tool: ignore where it falls. `@wN>` pause, `@sN>` speed, `@iN>`/`@id>` and `@fNNNN>` faces, `@un>` the
  hero's name, `@tn>` the team's name. `~~` for ～～ is wanted. `（ ）` are thoughts.
- The speaker comes from our own reader of the game's scripts and is sometimes wrong. If the words prove another speaker, judge the
  line by the real one and say so.

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the Japanese and say what it means.
- Consistency: names and terms exactly as in the glossary (grep it before you call a name unlisted); forms of address stable.
- Jokes and wordplay that lost their punch; abbreviated names or terms; stock phrases that read awkwardly in English.
- Voice, against the speaker's row in the style reference: quirks, register and emotional strength must come through.
- Naturalness: calques, stiff word order, repeated crutch phrases, wrong pronoun for a character.
- A reveal given away early (Oka is Oma, who the Dark Knight is, Lisa's birth).

Real problems only. A line that is right, but that you would have put differently, is not a finding.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker, reveal given away)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, a voice flattened, a joke dead)
#### Minor (style)
One line each: `- id | JP gist | problem | complete English line to put there`. One id a line, in full: the same problem in three
lines is three lines of the report. Remarks that ask for no change go under Assessment. The replacement line keeps every `@` code of the
Japanese in order and leaves out `[n]`; it has to fit 3 lines of about 36 letters.
### Assessment
Approved | Needs fixes - one sentence why.
