#!/usr/bin/env python3
"""Deliver the zero-g ramen corgi illustration to the output folder.

The picture itself is the entry: a corgi astronaut inside a cupola,
slurping a halo of escaped noodles while Earth fills the window.
This script does no drawing at all. It sanity-checks the shipped
PNG (magic bytes, IHDR dimensions, a one-mebibyte ceiling) and then
copies the verified bytes to entry.png under the output directory,
which MAKEFUN_OUTPUT_DIR can relocate for local runs.
"""

import hashlib
import os
import shutil
import struct
import sys

TITLE = "ZERO-G RAMEN HAS ESCAPED"
BLURB = "One corgi, one cupola, and a noodle halo drifting over Earth."
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SIZE_CEILING = 1024 * 1024
EXPECTED_EDGE = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def read_header(path):
    """Return (width, height) parsed from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        signature = handle.read(8)
        if signature != PNG_SIGNATURE:
            raise SystemExit("entry.png does not start with PNG magic")
        chunk_length = struct.unpack(">I", handle.read(4))[0]
        chunk_kind = handle.read(4)
        if chunk_kind != b"IHDR" or chunk_length < 13:
            raise SystemExit("first PNG chunk is not a sane IHDR")
        ihdr = handle.read(13)
    width, height = struct.unpack(">II", ihdr[:8])
    return width, height


def digest_of(path):
    """SHA-256 of the whole file, read in modest blocks."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            hasher.update(block)
    return hasher.hexdigest()


def main():
    if not os.path.isfile(SOURCE):
        raise SystemExit("missing shipped illustration: entry.png")
    byte_count = os.path.getsize(SOURCE)
    if byte_count == 0 or byte_count > SIZE_CEILING:
        raise SystemExit(f"entry.png is {byte_count} bytes, outside the gate")
    width, height = read_header(SOURCE)
    if (width, height) != (EXPECTED_EDGE, EXPECTED_EDGE):
        raise SystemExit(f"unexpected canvas {width}x{height}, want square 1024")
    destination_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(destination_dir, exist_ok=True)
    destination = os.path.join(destination_dir, "entry.png")
    if os.path.abspath(destination) != os.path.abspath(SOURCE):
        shutil.copyfile(SOURCE, destination)
    source_digest = digest_of(SOURCE)
    if digest_of(destination) != source_digest:
        raise SystemExit("delivered copy does not match the shipped bytes")
    print(TITLE)
    print(BLURB)
    print(f"entry.png {width}x{height}, {byte_count} bytes, sha256 {source_digest}")
    print(f"delivered to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
