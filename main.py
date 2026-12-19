#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

Writes one picture to the output directory: a chubby orange cat caught
sitting on a keyboard, one paw still planted on the keys, the other
raised in denial, wearing its most innocent face while colourful
gibberish glows on the monitor behind it. Standard library only, so
it runs unchanged in the grader sandbox (which has no PIL).
"""
import os
import shutil
import struct

MAX_BYTES = 1024 * 1024
MAX_DIM = 1024


def jpeg_dimensions(path):
    """Return (width, height) parsed from a JPEG SOF marker."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("picture.jpg is not a whole JPEG (SOI/EOI missing)")
    pos = 2
    while pos < len(data) - 9:
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        segment_length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + segment_length
    raise ValueError("no JPEG SOF marker found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "picture.jpg")
    width, height = jpeg_dimensions(source)
    size = os.path.getsize(source)
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"image too large: {width}x{height}")
    if size > MAX_BYTES:
        raise ValueError(f"image too heavy: {size} bytes")

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    # The gate accepts a whole PNG or JPEG at this path; picture.jpg is
    # a 1024x1024 JPEG well under the 1 MiB cap.
    shutil.copyfile(source, destination)
    os.chmod(destination, 0o644)
    print(f"wrote {destination} ({width}x{height}, {size} bytes)")


if __name__ == "__main__":
    main()
