"""News-image 3 Dec 2026 entry program (standard library only).

The grading container installs nothing, so this entrypoint uses only
the Python standard library. The entry image was rendered by
render.py (Pillow, run during the build) and is tracked in this
repository as entry.png; this program places that exact image into
the grader's output directory.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or here
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    if os.path.abspath(source) != os.path.abspath(target):
        shutil.copyfile(source, target)
        os.chmod(target, 0o644)
    return 0


if __name__ == "__main__":
    sys.exit(main())
