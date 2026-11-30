#!/usr/bin/env python3
"""Run the NEWS-29 entry for the make.fun news-image-20261129 bounty.

The finished picture is rendered ahead of time by
build_news29_ivory_rebuild.py and stored beside this file as
entry-ivory-rebuild.png. All this script does is place an exact copy of
that picture into the output folder under the name entry.png.

Only the Python standard library is used, nothing is fetched from the
network, and the copy is byte for byte identical every time, so repeated
runs always produce the same output file.
"""
import os
import shutil

BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE, "entry-ivory-rebuild.png")


def main():
    if not os.path.isfile(SOURCE):
        raise SystemExit(
            "source image entry-ivory-rebuild.png not found next to main.py"
        )
    destination = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(destination, exist_ok=True)
    shutil.copyfile(SOURCE, os.path.join(destination, "entry.png"))


if __name__ == "__main__":
    main()
