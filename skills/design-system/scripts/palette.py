#!/usr/bin/env python3
"""Build a perceptually even tint/shade ramp (50..950) from one brand color using OKLCH.

Usage:
    python3 palette.py "#2563eb"
    python3 palette.py "#2563eb" --name brand --css

Each step keeps the hue, sets a target OKLCH lightness, and tapers chroma near
white and black so tints do not look neon and shades do not look muddy. The
contrast columns tell you which steps can carry text on white and on near-black.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from colorlib import contrast_ratio, hex_to_oklch, oklch_to_hex  # noqa: E402

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
LIGHTNESS = [0.97, 0.93, 0.87, 0.79, 0.70, 0.62, 0.54, 0.46, 0.38, 0.30, 0.22]
CHROMA_FACTOR = [0.12, 0.25, 0.45, 0.7, 0.9, 1.0, 1.0, 0.92, 0.8, 0.66, 0.5]
WHITE, DARK = "#ffffff", "#0b0b0f"


def ramp(color: str) -> list[tuple[int, str]]:
    _, c, h = hex_to_oklch(color)
    c = max(c, 0.02)  # keep a hint of hue for near-greys
    return [(step, oklch_to_hex(l, c * f, h)) for step, l, f in zip(STEPS, LIGHTNESS, CHROMA_FACTOR)]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("color")
    p.add_argument("--name", default="primary")
    p.add_argument("--css", action="store_true", help="print CSS custom properties only")
    a = p.parse_args(argv)
    r = ramp(a.color)
    if a.css:
        print(":root {")
        for step, hx in r:
            print(f"  --color-{a.name}-{step}: {hx};")
        print("}")
        return 0
    print(f"{'step':>5}  {'hex':8}  {'on white':>8}  {'on dark':>8}")
    for step, hx in r:
        print(f"{step:>5}  {hx:8}  {contrast_ratio(hx, WHITE):8.2f}  {contrast_ratio(hx, DARK):8.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
