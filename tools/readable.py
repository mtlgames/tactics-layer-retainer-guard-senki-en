"""readable.py [--en]: the dialogue as plain reading text, work/read/NNN.txt per scenario ("speaker: line"; codes left out).

    python -X utf8 tools/readable.py          Japanese, for the synopsis and term lists
    python -X utf8 tools/readable.py --en     English where there is some
"## NNN_EE" starts an event; @un> shows as {hero}, @tn> as {team}; "- a / b" is a choice."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import script
import textboxes

OUT = Path(__file__).resolve().parents[1] / "work/read"


def flat(text):
    text = text.replace("@un>", "{hero}").replace("@tn>", "{team}")
    return re.sub(r"@[a-z]+\d*>?", "", text).strip()


def main():
    english = "--en" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, rows in script.load().items():
        if not name.startswith("scenario/"):
            continue
        out, event, speaker = [], None, None
        for r in rows:
            if r["id"][:6] != event:
                event, speaker = r["id"][:6], None
                out.append(f"## {event}")
            raw = english and r["en"] or r["jp"]
            if r["box"] == "choice":
                out.append("- " + flat(raw).replace(script.NL, " / "))
                speaker = None
                continue
            text = flat(raw).replace(script.NL, " " if english else "")
            if r["speaker"] == speaker:  # one speaker's boxes in a row share a line
                out[-1] += " | " + text
            else:
                out.append(f"{r['speaker'].replace('%s', '{hero}')}: {text}")
                speaker = r["speaker"]
        text = "\n".join(out) + "\n"
        total += len(text)
        (OUT / f"{name[-3:]}.txt").write_text(text, encoding="utf-8", newline="\n")
    print(f"{total} characters in {OUT}")


if __name__ == "__main__":
    main()
