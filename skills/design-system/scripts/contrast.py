#!/usr/bin/env python3
"""Check WCAG 2.x contrast between two colors, and suggest a passing alternative.

Usage:
    python3 contrast.py "#6b7280" "#ffffff"
    python3 contrast.py "#6b7280" "#ffffff" --target 4.5
Exit code 0 if the pair meets --target (default 4.5), else 1.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from colorlib import contrast_ratio, hex_to_oklch, oklch_to_hex, parse_hex, to_hex, wcag_levels  # noqa: E402


def suggest(fg: str, bg: str, target: float) -> str | None:
    """Adjust the foreground's OKLCH lightness (keeping hue) until it meets the target.

    Searches both darker and lighter directions and returns the passing color
    closest in lightness to the original, or None if neither direction works.
    """
    L, C, H = hex_to_oklch(fg)
    best = None
    for direction in (-1, 1):
        step = 0.005
        l2 = L
        while 0.0 <= l2 <= 1.0:
            candidate = oklch_to_hex(l2, C, H)
            if contrast_ratio(candidate, bg) >= target:
                dist = abs(l2 - L)
                if best is None or dist < best[0]:
                    best = (dist, candidate)
                break
            l2 += direction * step
    return best[1] if best else None


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("foreground")
    p.add_argument("background")
    p.add_argument("--target", type=float, default=4.5, help="required ratio (default 4.5)")
    args = p.parse_args(argv)
    fg, bg = to_hex(parse_hex(args.foreground)), to_hex(parse_hex(args.background))
    ratio = contrast_ratio(fg, bg)
    print(f"{fg} on {bg}: {ratio:.2f}:1")
    for name, ok in wcag_levels(ratio).items():
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if ratio >= args.target:
        return 0
    s = suggest(fg, bg, args.target)
    if s:
        print(f"Suggestion: {s} gives {contrast_ratio(s, bg):.2f}:1 (same hue, adjusted lightness)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
