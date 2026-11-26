#!/usr/bin/env python3
"""Texts From Your Future Self — make.fun entry (program/v1).

Writes one funny text message, sent back by the writer's future self,
to /output/entry.txt. Standard library only, fully deterministic:
every run writes the same bytes.

The line is pinned inside the program with its exact character count,
byte count and SHA-256 hash. verify() checks all three, plus the
competition gate (1-200 UTF-8 characters, not only white space),
before anything is written, so a changed line can never slip through.
"""

import hashlib
import os
import sys

TEXT = (
    "It's you from 2042. The junk drawer is a museum now \u2014 "
    "tourists pay $12 to see the tangled cables, and you're the "
    "tour guide. Wear the good shoes. This is the special occasion."
)

EXPECTED_CHARS = 175
EXPECTED_BYTES = 177
EXPECTED_SHA256 = "ccfc20167cb54c52b86989c568b875a68d0946cac78340161b319bc89ce5248c"


def check_text(text):
    """Check the line against the pinned values and the competition gate."""
    if not 1 <= len(text) <= 200:
        raise ValueError(f"gate: {len(text)} characters, need 1-200")
    if not text.strip():
        raise ValueError("gate: text is only white space")
    encoded = text.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        raise ValueError(
            f"bytes: got {len(encoded)}, expected {EXPECTED_BYTES}"
        )
    digest = hashlib.sha256(encoded).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"sha256: got {digest}, expected {EXPECTED_SHA256}")
    return encoded


def verify(path, data):
    """Read the written file back and confirm it is exactly `data`."""
    try:
        with open(path, "rb") as handle:
            on_disk = handle.read()
    except OSError as exc:
        print(f"cannot read back {path}: {exc}", file=sys.stderr)
        return False
    if hashlib.sha256(on_disk).hexdigest() != EXPECTED_SHA256:
        print("read-back sha256 mismatch", file=sys.stderr)
        return False
    if on_disk != data:
        print("read-back mismatch: disk bytes differ from TEXT", file=sys.stderr)
        return False
    if len(on_disk) != EXPECTED_BYTES:
        print("read-back byte count mismatch", file=sys.stderr)
        return False
    return True


def main():
    encoded = check_text(TEXT)
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "wb") as handle:
        handle.write(encoded)
    # Read it back and confirm what landed on disk is exactly the line.
    if not verify(out_path, encoded):
        raise ValueError("read-back mismatch: disk bytes differ from TEXT")
    print(f"wrote {len(encoded)} bytes to {out_path}")
    print(f"chars: {len(TEXT)}  sha256: {EXPECTED_SHA256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
