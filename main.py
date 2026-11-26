#!/usr/bin/env python3
"""One Emoji, One Smile — entry program.

Writes exactly one emoji to /output/entry.txt: the beaming face with
smiling eyes (U+1F604).

Why this emoji: a big, genuine, eyes-smiling grin is the most contagious
kind of smile — warm and friendly at first glance, readable the same way
by a stranger of any age or background, with no irony, intimacy,
sarcasm, or flirtation. It is a deliberately joyful grin rather than
the plain default smiley, and it needs no context to land.
"""

import os
import sys
import tempfile
import unicodedata

EMOJI = "\U0001F604"  # 😄 BEAMING FACE WITH SMILING EYES
OUTPUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.txt")


def validate_entry(text: str) -> str | None:
    """Return an error message if `text` fails the competition gate.

    The gate requires UTF-8 text of 1 to 8 characters, not only white
    space; this entry additionally requires exactly one code point that
    is an emoji (Unicode category So / symbol, other) so a stray
    combining mark or variation selector can never sneak in.
    """
    if not 1 <= len(text) <= 8:
        return f"entry must be 1-8 characters, got {len(text)}"
    if text.isspace():
        return "entry must not be only whitespace"
    if len(text) != 1:
        return f"entry must be exactly one emoji, got {len(text)} characters"
    if unicodedata.category(text) != "So":
        return (f"entry must be a single emoji symbol, got category "
                f"{unicodedata.category(text)}")
    return None


def write_entry(path: str) -> int:
    error = validate_entry(EMOJI)
    if error is not None:
        print(f"refusing to write: {error}", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(EMOJI)

    # Round-trip check: read it back and confirm it is byte-identical
    # to exactly the one emoji we intended to write.
    with open(path, "rb") as f:
        raw = f.read()
    if raw != EMOJI.encode("utf-8"):
        print(f"round-trip mismatch: wrote {EMOJI.encode('utf-8')!r}, "
              f"read back {raw!r}", file=sys.stderr)
        return 1

    print(f"wrote {EMOJI} ({len(raw)} bytes) to {path}")
    return 0


def self_test() -> int:
    """Write to a temp dir and re-validate the result end to end."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "entry.txt")
        if write_entry(path) != 0:
            return 1
        with open(path, encoding="utf-8") as f:
            text = f.read()
        error = validate_entry(text)
        if error is not None:
            print(f"self-test failed: {error}", file=sys.stderr)
            return 1
    print("self-test passed: exactly one emoji, gate-valid, round-trip OK")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        return self_test()
    if len(sys.argv) > 1:
        print(f"unknown argument: {sys.argv[1]}", file=sys.stderr)
        return 2
    return write_entry(OUTPUT_PATH)


if __name__ == "__main__":
    raise SystemExit(main())
