#!/usr/bin/env python3
"""Put the 18 November 2026 front page where the harness reads it.

The picture was drawn while this entry was built: design/make_page.py holds the
script that drew it, and entry.png beside this file is what that script wrote.
This program copies those bytes to /output/entry.png after checking them, so
two runs write one file byte for byte -- no clock, no randomness.
"""

from pathlib import Path
import hashlib
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
IMAGE_LIMIT = 1024 * 1024
EDGE_LIMIT = 1024


def whole_png(data: bytes) -> bool:
    """A PNG that opens on its signature and closes on its IEND chunk."""
    return data.startswith(PNG_SIGNATURE) and data.endswith(b"IEND\xaeB`\x82")


def declared_size(data: bytes):
    """The width and height in the IHDR chunk, or None if this is not a PNG."""
    if not whole_png(data) or data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"the source image is missing: {source}", file=sys.stderr)
        return 1

    data = source.read_bytes()
    if not whole_png(data):
        print("the source image is not a whole PNG", file=sys.stderr)
        return 1
    if len(data) > IMAGE_LIMIT:
        print(f"{len(data)} bytes is over the {IMAGE_LIMIT} byte cap", file=sys.stderr)
        return 1

    size = declared_size(data)
    if size is None or size[0] > EDGE_LIMIT or size[1] > EDGE_LIMIT:
        print(f"the image declares {size}, over the {EDGE_LIMIT} pixel cap", file=sys.stderr)
        return 1

    target = Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)

    written = target.read_bytes()
    if written != data:
        print("the copy does not match the source byte for byte", file=sys.stderr)
        return 1
    print(f"wrote {target}: {size[0]}x{size[1]}, {len(written)} bytes, "
          f"sha256 {hashlib.sha256(written).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
