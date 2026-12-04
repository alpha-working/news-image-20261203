"""Entry for news-image-20261203: copy the day's front-page image to output."""

import os
import shutil
from pathlib import Path

here = Path(__file__).resolve().parent
source = here / "entry.png"
if not source.is_file():
    raise SystemExit("entry.png missing beside main.py")
out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
out_dir.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, out_dir / "entry.png")
