#!/usr/bin/env python3
"""Entry for make.fun: One Image - Dog Pretending It Never Touched the Sofa Cushion.

The artwork (entry.jpg, 1024x1024) ships in this repository: a golden
retriever sitting proudly amid exploded teal-cushion fluff, wearing the
evidence - a stuffing wig, a fluff beard, and the torn cushion cover
with its zipper draped over one ear - while glancing away, innocent.
The grader runs this program, which verifies the image really is a
1024x1024 JPEG under the 1 MiB gate, then copies it to the output
folder as entry.png (the rules accept a whole PNG or JPEG there).
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
WANT_W = 1024
WANT_H = 1024


def jpeg_size(data):
    """Return (width, height) parsed from the JPEG start-of-frame marker."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry.jpg is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream at %d" % pos)
        marker = data[pos + 1]
        if marker == 0xFF:  # padding byte before a real marker
            pos += 1
            continue
        if marker == 0x01 or 0xD0 <= marker <= 0xD9:  # standalone, no length
            pos += 2
            continue
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        seg_len = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + seg_len
    raise ValueError("no start-of-frame marker found in entry.jpg")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError("image is %d bytes, gate is %d" % (len(data), MAX_BYTES))
    width, height = jpeg_size(data)
    if (width, height) != (WANT_W, WANT_H):
        raise ValueError("image is %dx%d, gate wants %dx%d" % (width, height, WANT_W, WANT_H))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    print("wrote %s (%d bytes, %dx%d)" % (dst, len(data), width, height))
    return 0


if __name__ == "__main__":
    sys.exit(main())
