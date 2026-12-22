"""Publish the left-on-read excuse after checking the bounty gate.

The one-sentence excuse sits in entry.txt beside this file. The gate
allows at most 240 characters and the brief bans the stock lines
about sleeping, bad wifi and dead phones, so this runner checks for
those too. A clean line is copied to the output folder and read back
byte for byte; anything else is refused with the reasons listed.
"""

import os
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
ENTRY_FILE = BASE / "entry.txt"
OUTPUT_DIR = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUTPUT_FILE = OUTPUT_DIR / "entry.txt"
LIMIT = 240
BANNED = ("wifi", "dead phone", "fell asleep", "just woke up")


def fetch_line():
    blob = ENTRY_FILE.read_bytes()
    if blob.startswith(b"\xef\xbb\xbf"):
        raise SystemExit("entry.txt starts with a byte order mark")
    if blob.endswith((b"\n", b"\r")):
        raise SystemExit("entry.txt ends with a newline")
    if b"\t" in blob:
        raise SystemExit("entry.txt contains a tab")
    return blob.decode("utf-8")


def check_line(line):
    faults = []
    if "\n" in line or "\r" in line:
        faults.append("the excuse spans more than one line")
    if not line.strip() or line != line.strip():
        faults.append("the excuse has stray outer whitespace")
    if "  " in line:
        faults.append("the excuse contains a double space")
    if not line.endswith((".", "!", "?")):
        faults.append("the excuse lacks closing punctuation")
    if len(line) > LIMIT:
        faults.append(f"{len(line)} chars is over the {LIMIT} gate")
    if "read" not in line or "braver version" not in line:
        faults.append("the braver-self twist is missing")
    lowered = line.lower()
    for phrase in BANNED:
        if phrase in lowered:
            faults.append(f"stock excuse phrase present: {phrase}")
    if line.count(";") > 1:
        faults.append("two semicolons make it feel rehearsed")
    if len(line.split()) < 8:
        faults.append("the excuse is too short to feel real")
    if "shift" not in line:
        faults.append("the closing shift joke is missing")
    return faults


def emit(line):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(line, encoding="utf-8")
    if OUTPUT_FILE.read_bytes() != ENTRY_FILE.read_bytes():
        raise SystemExit("the published copy differs from entry.txt")
    return OUTPUT_FILE


def main():
    line = fetch_line()
    faults = check_line(line)
    if faults:
        raise SystemExit("entry rejected: " + "; ".join(faults))
    destination = emit(line)
    print(f"left-on-read excuse accepted: {len(line)} chars, "
          f"{len(line.split())} words -> {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
