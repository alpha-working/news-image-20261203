#!/usr/bin/env python3
"""Deterministic entry writer for the news-image bounty.

The official harness stages the repository read-only and expects the
program to place entry.png in the writable output directory named by
the MAKEFUN_OUTPUT_DIR environment variable. Writing to a relative
path in the (read-only) working directory crashes with PermissionError,
so this program copies the committed entry.png next to this script into
the output directory using only the standard library. The image bytes
are reproduced exactly on every execution.
"""

import hashlib
import os
import sys


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    cwd = os.getcwd()
    src = None
    for cand in (os.path.join(script_dir, "entry.png"),
                 os.path.join(cwd, "entry.png")):
        if os.path.isfile(cand):
            src = cand
            break
    if src is None:
        print("entry.png source not found", file=sys.stderr)
        return 1
    with open(src, "rb") as f:
        data = f.read()
    want = hashlib.sha256(data).hexdigest()
    dests = []
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        dests.append(os.path.join(out_dir, "entry.png"))
    dests.append(os.path.join(cwd, "entry.png"))
    dests.append(os.path.join(script_dir, "entry.png"))
    seen = set()
    for dest in dests:
        dest = os.path.abspath(dest)
        if dest in seen:
            continue
        seen.add(dest)
        try:
            if os.path.isfile(dest) and sha256_of(dest) == want:
                return 0
            parent = os.path.dirname(dest)
            if parent:
                os.makedirs(parent, exist_ok=True)
            tmp = dest + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, dest)
            if sha256_of(dest) == want:
                return 0
        except OSError:
            try:
                if os.path.isfile(dest) and sha256_of(dest) == want:
                    return 0
            except OSError:
                pass
            continue
    print("could not place entry.png in any writable destination", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
