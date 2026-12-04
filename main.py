#!/usr/bin/env python3
"""Write the prepared news image to the grader output directory.

The image bytes are fixed in entry.png beside this file, so repeated runs
write identical bytes. Only the Python standard library is used.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, output_dir / "entry.png")


if __name__ == "__main__":
    main()
