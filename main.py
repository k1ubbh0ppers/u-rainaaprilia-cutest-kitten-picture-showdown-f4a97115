#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown entry.

Copies the bundled AI-generated kitten picture to the output directory
as entry.png.

The picture is shipped in this repository as ``entry.png``.  (While the
entry is being assembled the file may still carry the image generator's
working name, ``media-generation-*.png``; the lookup below prefers
``entry.png`` and otherwise takes the single PNG sitting next to this
script, so the copy works either way.)
"""

import glob
import os
import shutil
import sys

MAX_BYTES = 1_048_576


def find_bundled_image(here: str) -> str:
    preferred = os.path.join(here, "entry.png")
    if os.path.isfile(preferred):
        return preferred
    pngs = sorted(
        p
        for p in glob.glob(os.path.join(here, "*.png"))
        if os.path.isfile(p)
    )
    if len(pngs) == 1:
        return pngs[0]
    raise SystemExit(
        f"Expected exactly one bundled PNG next to main.py, found {len(pngs)}"
    )


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = find_bundled_image(here)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        print(
            f"Output too large: {size} bytes (gate is <= {MAX_BYTES}). "
            "Resize the bundled picture to 1024x1024 first.",
            file=sys.stderr,
        )
        return 1
    # Verify the copy is a whole, readable PNG before declaring success.
    with open(dst, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        print("Output is not a valid PNG", file=sys.stderr)
        return 1
    # IHDR chunk: width and height are big-endian uint32 at bytes 16..24.
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if (width, height) != (1024, 1024):
        print(
            f"Output is {width}x{height} (gate is exactly 1024x1024). "
            "Resize the bundled picture to 1024x1024 first.",
            file=sys.stderr,
        )
        return 1
    print(f"Wrote {dst} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
