"""check_jp.py: leftover-Japanese release check across the built ROM, decompressed text/data files, and tour draw logs.

    python -X utf8 tools/check_jp.py

Runs:
1. The skill's jp_left.py on build/tactics-layer_en.nds against the original ROM (--sjis).
2. The skill's jp_left.py on every decompressed scenario/ and data/ file of the built ROM (masking only the proven
   non-drawn developer labels in script.skipped, D12 / tests/test_script.py).
3. If work/qa/tour/run/log/*/log.txt exists, verifies no Japanese string was drawn at runtime (excluding full-width
   Latin letters used inside the name-entry editor plate at 02049688)."""
import pathlib
import re
import subprocess
import sys
import tempfile

import ndspy.rom

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build
import script
import unpack
from skill import SCRIPTS

PY = [sys.executable, "-X", "utf8"]
JP_LEFT = str(pathlib.Path(SCRIPTS) / "jp_left.py")
JP_CHAR = re.compile(r"[\u3000-\u30ff\u4e00-\u9fff\uff00-\uff04\uff06-\uffef]")  # excludes full-width ％ (D23)


def check_raw():
    r = subprocess.run([*PY, JP_LEFT, str(build.OUT), "--orig", str(build.ROM), "--sjis"], cwd=ROOT)
    return r.returncode


def check_decompressed():
    rom = ndspy.rom.NintendoDSRom(build.OUT.read_bytes())
    raw_fs = unpack.files(rom)
    fs = {n: bytearray(d) for n, d in raw_fs.items() if n.startswith(("scenario/", "data/"))}
    for n, a, b, _ in script.skipped(raw_fs):
        if n in fs:
            fs[n][a:b] = bytes(b - a)
    with tempfile.TemporaryDirectory() as tmp:
        blob = pathlib.Path(tmp) / "unpacked_text.bin"
        buf = bytearray()
        for n in sorted(fs):
            buf += fs[n] + b"\x00\x00\x00\x00"
        blob.write_bytes(buf)
        r = subprocess.run([*PY, JP_LEFT, str(blob), "--sjis"], cwd=ROOT)
        return r.returncode


def check_logs():
    logs = sorted((ROOT / "work/qa/tour/run/log").glob("*/log.txt"))
    if not logs:
        print("check_jp: no tour draw logs found (skipped runtime log scan)")
        return 0
    hits = []
    for log in logs:
        for m in re.finditer(r"^(DRAW .* |PLATE (\w+) )(\w+)$", log.read_text(errors="replace"), re.M):
            text = bytes.fromhex(m[3]).decode("cp932", "replace")
            if m[2] == "02049688" and all("\uff01" <= c <= "\uff5e" or c == "\u3000" for c in text):
                continue  # full-width Latin/space inside the name-entry editor
            if JP_CHAR.search(text):
                hits.append(f"{log.parent.name}: {m[1].strip()} -> {text!r}")
    if hits:
        print("\n".join(hits[:30]))
        print(f"check_jp: {len(hits)} Japanese strings drawn in {len(logs)} runtime logs")
        return 1
    print(f"check_jp: 0 Japanese strings drawn across {len(logs)} runtime logs")
    return 0


def main():
    for name, fn in (("raw ROM", check_raw), ("decompressed scenario/+data/", check_decompressed), ("runtime draw logs", check_logs)):
        rc = fn()
        if rc:
            print(f"check_jp FAILED at {name}")
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
