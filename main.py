#!/usr/bin/env python3
"""Emit the snowman beach-job picture as the bounty entry.

Reads the bundled PNG that sits next to this script, checks that it
really is a 1024x1024 PNG, and writes it out as ``entry.png`` in the
output directory named by ``MAKEFUN_OUTPUT_DIR`` (default ``/output``).
Standard library only; the bytes are copied unchanged, so every run
produces a byte-identical entry.
"""

import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or None if invalid."""
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        return None
    # First chunk must be a 13-byte IHDR:
    # length(4) + type(4) + width(4) + height(4) + 5 more header bytes.
    (ihdr_length,) = struct.unpack(">I", data[8:12])
    if ihdr_length != 13 or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "snowman-beach-job.png"
    if not source.is_file():
        return fail(f"missing bundled picture: {source.name}")

    data = source.read_bytes()
    dimensions = png_dimensions(data)
    if dimensions is None:
        return fail(f"{source.name} is not a valid PNG file")
    width, height = dimensions
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        return fail(
            f"{source.name} is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination = output_dir / "entry.png"
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
    except OSError as exc:
        return fail(f"could not write {destination}: {exc.strerror or exc}")
    print(f"wrote {destination} ({width}x{height}, {len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
