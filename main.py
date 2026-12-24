#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise — make.fun one-image entry.

The entry is a single warm comedy photograph: grandpa fast asleep in his
favorite armchair in the middle of the frame while his whole family is
frozen mid-surprise-birthday around him — cake with lit candles, balloons,
party hats, everyone caught between shouting and shushing. At his feet the
old family dog is asleep in the same pose wearing a tiny party hat.

This program simply copies the bundled entry.png next to this file to the
output location the grader reads. It uses only the Python standard library
and never touches the output directory itself (no mkdir/rm/chmod on it):
in the grader that directory is a mount owned by another user, so the only
safe operation is writing the file inside it.
"""

import os
import shutil
import sys

# PNG files always start with this 8-byte signature.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The gate accepts at most 1024x1024 pixels and 1 MiB; the bundled image
# is 736x736 and under that byte limit, and we re-check the header here so
# a corrupted bundle fails loudly instead of producing an invalid entry.
MAX_BYTES = 1024 * 1024


def bundled_image_path() -> str:
    """Return the path of entry.png sitting beside this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_path() -> str:
    """Where the finished image must land.

    Defaults to /output/entry.png as the competition requires. The
    ENTRY_OUTPUT environment variable may override it for local testing,
    so a dry run never has to write into a real /output directory.
    """
    return os.environ.get("ENTRY_OUTPUT", "/output/entry.png")


def check_png_header(path: str) -> int:
    """Verify the file exists, is non-empty, and really is a PNG.

    Returns the file size in bytes. Raises SystemExit with a clear
    message when anything is wrong, because submitting a broken image
    would silently score zero.
    """
    if not os.path.isfile(path):
        raise SystemExit(f"error: bundled image not found: {path}")
    size = os.path.getsize(path)
    if size == 0:
        raise SystemExit(f"error: bundled image is empty: {path}")
    with open(path, "rb") as handle:
        signature = handle.read(len(PNG_SIGNATURE))
    if signature != PNG_SIGNATURE:
        raise SystemExit(f"error: bundled image is not a PNG: {path}")
    if size > MAX_BYTES:
        raise SystemExit(
            f"error: bundled image is {size} bytes, over the 1 MiB gate limit"
        )
    # The IHDR chunk follows the signature: 4-byte length, "IHDR", then
    # width and height as big-endian 32-bit integers. Reading them here
    # catches an oversized image before it ever reaches the grader.
    with open(path, "rb") as handle:
        handle.seek(len(PNG_SIGNATURE) + 8)
        dimensions = handle.read(8)
    if len(dimensions) == 8:
        width = int.from_bytes(dimensions[0:4], "big")
        height = int.from_bytes(dimensions[4:8], "big")
        if width > 1024 or height > 1024:
            raise SystemExit(
                f"error: bundled image is {width}x{height}, "
                "over the 1024x1024 gate limit"
            )
        print(f"bundled image: {width}x{height}, {size} bytes")
    return size


def main() -> int:
    source = bundled_image_path()
    destination = output_path()

    size = check_png_header(source)

    # Copy byte-for-byte so the output is deterministic: every run of
    # this program produces exactly the same entry.png.
    shutil.copyfile(source, destination)

    written = os.path.getsize(destination)
    if written != size:
        raise SystemExit(
            f"error: wrote {written} bytes but source is {size} bytes"
        )

    print(f"wrote {destination} ({written} bytes) from {source}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
