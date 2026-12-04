"""Entry program for the 3 December 2026 news image.

Copies the finished broadsheet image held in this repository to the
output directory the grader reads. Standard library only, no network,
and every run writes identical bytes.
"""
import os
import shutil
from pathlib import Path


def output_dir():
    named = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if named:
        return Path(named)
    default = Path("/output")
    return default if default.parent.exists() else Path("out")


def main():
    here = Path(__file__).resolve().parent
    out_dir = output_dir()
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(here / "entry.png", out_dir / "entry.png")


if __name__ == "__main__":
    main()
