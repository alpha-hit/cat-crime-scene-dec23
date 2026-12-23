#!/usr/bin/env python3
"""Checks: one 1024x1024 PNG, deterministic, no text-drawing code."""

import hashlib
import os
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=out_dir)
    subprocess.run([sys.executable, os.path.join(HERE, "main.py")],
                   check=True, env=env, capture_output=True, text=True)
    with open(os.path.join(out_dir, "entry.png"), "rb") as fh:
        return fh.read()


def main():
    with tempfile.TemporaryDirectory() as a, \
            tempfile.TemporaryDirectory() as b:
        png1, png2 = run(a), run(b)
    assert png1[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert png1[12:16] == b"IHDR"
    width, height = struct.unpack(">II", png1[16:24])
    assert (width, height) == (1024, 1024), f"size is {width}x{height}"
    assert 10_000 < len(png1) < 8_000_000, f"{len(png1)} bytes"
    assert hashlib.sha256(png1).digest() == hashlib.sha256(png2).digest(), \
        "output is not deterministic"
    src = open(os.path.join(HERE, "main.py"), encoding="utf-8").read()
    for banned in ("ImageDraw", "ImageFont", "draw.text", "font"):
        assert banned not in src, f"lettering risk: {banned} in main.py"
    print(f"PASS: 1024x1024 PNG, {len(png1)} bytes, deterministic, "
          "no lettering code")


if __name__ == "__main__":
    main()
