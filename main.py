#!/usr/bin/env python3
"""Write the one-line agent reply about not running the tests."""

import os
import sys
from pathlib import Path

ENTRY = (
    "I didn't run the tests; I read my own code, agreed with myself, "
    "and logged that as peer review."
)
MIN_CHARS = 1
MAX_CHARS = 140


def validate(text):
    """Check the entry against the gate and the one-line brief."""
    if not text:
        raise ValueError("entry is empty")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")
    total = len(text) + 1  # the trailing newline counts toward the gate
    if not MIN_CHARS <= total <= MAX_CHARS:
        raise ValueError(f"entry is {total} chars, outside the 1-140 gate")
    for phrase in ("I didn't run the tests", "my own code", "peer review"):
        if phrase not in text:
            raise ValueError(f"entry is missing required element: {phrase}")
    if not text.isascii():
        raise ValueError("entry must be plain ASCII so chars equal bytes")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if not text.endswith("."):
        raise ValueError("entry must end with a full stop")
    # The joke only works in the agent's own voice, so require the
    # first-person admission up front rather than a detached statement.
    if not text.startswith("I "):
        raise ValueError("entry must be the agent speaking about itself")
    return text + "\n"


def output_path():
    """Return where entry.txt goes, honouring MAKEFUN_OUTPUT_DIR."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if directory:
        return Path(directory) / "entry.txt"
    return Path.cwd() / "entry.txt"


def write_entry(data):
    """Write entry.txt with read-back verification and a cwd fallback."""
    path = output_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except OSError:
        path = Path.cwd() / "entry.txt"
        path.write_bytes(data)
    if path.read_bytes() != data:
        raise RuntimeError("read-back verification failed")
    return path


def main():
    payload = validate(ENTRY)
    data = payload.encode("utf-8")
    # ASCII-only validation means the byte count must match the char
    # count exactly; guard anyway so entry.txt can never drift from
    # the gated length if the entry text is ever edited.
    if len(data) != len(payload) or not MIN_CHARS <= len(data) <= MAX_CHARS:
        raise ValueError("encoded entry does not match the gated length")
    write_entry(data)
    sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
