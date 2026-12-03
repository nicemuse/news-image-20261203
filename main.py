#!/usr/bin/env python3
"""news-image-20261203 entrypoint (Python 3, standard library only).

The graded environment is a bare Python image: no Pillow and no font
files, so a drawing program cannot run there. Following the kit's own
simplest-entry pattern, this program copies the finished image the
repository holds (entry.png, drawn by draw.py in this repository) to
/output/entry.png. No network, deterministic: the output bytes are
exactly the bytes of entry.png, every run.

Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output, and an
optional argv[1] chooses the destination file directly.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

# The gate's limits for this competition (reference/gate.json).
MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def picture_size(path):
    """(width, height) from a PNG IHDR or a JPEG frame header, else None."""
    with open(path, "rb") as f:
        head = f.read(64 * 1024)
    png_sig = b"\x89PNG\r\n\x1a\n"
    if head[:8] == png_sig and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        return w, h
    if head[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(head) and head[at] == 0xFF:
            marker = head[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", head[at + 5:at + 9])
                return w, h
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + struct.unpack(">H", head[at + 2:at + 4])[0]
    return None


def main():
    if len(sys.argv) > 1:
        dest = sys.argv[1]
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        dest = os.path.join(out_dir, "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    shutil.copyfile(SOURCE, dest)

    # Name each gate limit the picture is past, on stderr, as the kit's
    # starter does; the copy is written either way.
    size_bytes = os.path.getsize(SOURCE)
    dims = picture_size(SOURCE)
    problems = []
    if size_bytes > MAX_BYTES:
        problems.append(f"picture cap: entry.png is {size_bytes} bytes (max {MAX_BYTES})")
    if dims is None:
        problems.append("picture: entry.png is neither a PNG nor a JPEG whose size can be read")
    elif dims[0] > MAX_WIDTH or dims[1] > MAX_HEIGHT:
        problems.append(f"picture cap: entry.png is {dims[0]}x{dims[1]} pixels (max {MAX_WIDTH}x{MAX_HEIGHT})")
    for line in problems:
        print(line, file=sys.stderr)
    print("wrote", dest, os.path.getsize(dest), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
