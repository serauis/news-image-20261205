#!/usr/bin/env python3
"""Entrypoint for the 5 December 2026 world front page.

The image itself is composed ahead of time by compose.py (Pillow,
local only) and shipped as entry.png next to this file. At run time
this stdlib-only script copies it, byte for byte, to
$MAKEFUN_OUTPUT_DIR/entry.png, falling back to /output/entry.png
when the environment variable is not set.
"""

import os
import shutil
import sys
from pathlib import Path


def output_path() -> Path:
    """Resolve where entry.png must be delivered."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    directory = Path(configured) if configured else Path("/output")
    return directory / "entry.png"


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"entry.png not found next to main.py: {source}", file=sys.stderr)
        return 1
    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() != destination.resolve():
        shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
