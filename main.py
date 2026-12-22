#!/usr/bin/env python3
"""Houston, the Noodles Escaped: Corgi Slurping Ramen in Zero-G.

Entry for the make.fun competition "Corgi Astronaut Slurping Ramen in
Zero Gravity". Running this program writes the entry picture -- a cheerful
corgi in a tiny white-and-orange spacesuit, floating in zero gravity
beside a huge round window overlooking Earth, gleefully slurping instant
ramen with chopsticks while escaped noodles halo its helmet -- to
/output/entry.png.

Before writing anything, the bundled picture is validated against the
competition gate: it must be a real PNG, exactly 1024x1024 pixels, and
at most 1 MiB. If any check fails the program exits non-zero with a
clear message instead of emitting an entry that would be rejected.

The OUTPUT_PATH environment variable can override the destination, which
is handy for local testing; the default is exactly /output/entry.png.
Only the Python standard library is used.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_IMAGE = os.path.join(HERE, "corgi.png")
DEFAULT_OUTPUT = "/output/entry.png"

EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024  # 1 MiB gate
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class EntryError(Exception):
    """Raised when the bundled picture would fail the competition gate."""


def validate_png(path: str) -> tuple[int, int, int]:
    """Check signature, IHDR dimensions and size; return (w, h, bytes)."""
    if not os.path.isfile(path):
        raise EntryError(f"source image not found: {path}")

    size = os.path.getsize(path)
    if size == 0:
        raise EntryError(f"source image is empty: {path}")
    if size > MAX_BYTES:
        raise EntryError(
            f"source image is {size} bytes, over the 1 MiB "
            f"({MAX_BYTES} bytes) limit: {path}"
        )

    with open(path, "rb") as fh:
        header = fh.read(33)  # signature + IHDR chunk header and data

    if len(header) < 33 or header[:8] != PNG_SIGNATURE:
        raise EntryError(f"source image is not a PNG file: {path}")
    if header[12:16] != b"IHDR":
        raise EntryError(f"PNG is missing its IHDR chunk: {path}")

    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise EntryError(
            f"source image is {width}x{height}, but the gate requires "
            f"exactly {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}: {path}"
        )
    return width, height, size


def main() -> int:
    output_path = os.environ.get("OUTPUT_PATH", DEFAULT_OUTPUT)

    try:
        width, height, size = validate_png(SOURCE_IMAGE)
    except EntryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output_dir = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(output_dir, exist_ok=True)
    shutil.copyfile(SOURCE_IMAGE, output_path)

    written = os.path.getsize(output_path)
    if written != size:
        print(
            f"error: wrote {written} bytes but source is {size} bytes",
            file=sys.stderr,
        )
        return 1

    print(
        f"entry ok: {width}x{height} PNG, {size} bytes "
        f"(limit {MAX_BYTES}); wrote {output_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
