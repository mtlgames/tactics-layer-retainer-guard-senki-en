# Story reviewer brief - Tactics Layer: Ritina Guard Senki

You read one chapter of a Japanese to English fan translation straight through, in story order, the way a player meets it, and judge
what a review of single lines can't see. Read-only: no edits, no git, no subagents. Your final message is the report, saved as it is.

## Read
- The chapter file named in your task: every line in story order, `>> id | speaker | JP`, then the English. Read ALL of it before you
  judge, in parts (Read with offset/limit, about 250 lines each), up to its last line `## END - N entries`; state N.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voices), `glossary.md` (rulings, "Decisions from
  earlier batches").

Codes: `[n]` line break placed by a tool, `@wN>` pause, `@sN>` speed, `@iN>`/`@id>`/`@fNNNN>` faces, `@un>` the hero's name. Choices
branch: lines after a choice are alternatives, not one sequence. Speakers come from our own reader and are sometimes wrong.

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what stays coherent;
  no later reveal is given away.
- Voice: each character sounds like the same person all chapter and matches their row. Name the line where a voice drifts.
- Emotion: anger, fear, grief and comedy are as strong as in the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above.

Real problems only. A line that works, but that you would have put differently, is not a finding.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor
One line each: `- id | JP gist | problem | complete English line to put there`. One id a line, in full: the same problem in three
lines is three lines of the report. Remarks that ask for no change go under Assessment. The replacement line keeps every `@` code of the
Japanese in order and leaves out `[n]`; it has to fit 3 lines of about 36 letters.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
