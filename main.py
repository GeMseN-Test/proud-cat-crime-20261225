"""Write the approved wordless cat illustration to the grader output.

The final image was generated with Muse Image and approved as the preview.
This program only copies that exact file to /output/entry.png.
"""

import os
import struct
import sys
from pathlib import Path


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read width and height from the JPEG start-of-frame marker."""
    offset = 2
    while offset + 9 < len(data):
        if data[offset] != 0xFF:
            raise ValueError("invalid JPEG marker")
        marker = data[offset + 1]
        length = struct.unpack(">H", data[offset + 2 : offset + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[offset + 5 : offset + 9])
            return width, height
        offset += 2 + length
    raise ValueError("JPEG frame marker not found")


def main() -> int:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if not output_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1

    source = Path(__file__).resolve().parent / "entry.jpg"
    data = source.read_bytes()
    if len(data) > 1_048_576:
        print("entry image exceeds 1 MiB", file=sys.stderr)
        return 1
    if not data.startswith(b"\xff\xd8"):
        print("entry image is not a JPEG", file=sys.stderr)
        return 1
    try:
        if jpeg_size(data) != (1024, 1024):
            print("entry image is not 1024x1024", file=sys.stderr)
            return 1
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1

    destination_dir = Path(output_dir)
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / "entry.png"
    temporary = destination_dir / ".entry.png.tmp"
    with temporary.open("wb") as handle:
        handle.write(data)
        handle.flush()
        os.fchmod(handle.fileno(), 0o644)
    os.replace(temporary, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
