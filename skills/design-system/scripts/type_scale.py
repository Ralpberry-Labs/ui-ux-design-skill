#!/usr/bin/env python3
"""Generate a modular type scale as CSS custom properties.

Usage:
    python3 type_scale.py                       # base 16px, ratio 1.25, steps -2..5
    python3 type_scale.py --base 16 --ratio 1.2 --down 2 --up 6
    python3 type_scale.py --fluid --min-ratio 1.2 --max-ratio 1.333 --min-vw 360 --max-vw 1280

Named ratios: minor-second 1.067, major-second 1.125, minor-third 1.2,
major-third 1.25, perfect-fourth 1.333, augmented-fourth 1.414, perfect-fifth 1.5
"""
from __future__ import annotations

import argparse
import sys

RATIOS = {
    "minor-second": 1.067, "major-second": 1.125, "minor-third": 1.2, "major-third": 1.25,
    "perfect-fourth": 1.333, "augmented-fourth": 1.414, "perfect-fifth": 1.5,
}
NAMES = {-2: "xs", -1: "sm", 0: "base", 1: "lg", 2: "xl", 3: "2xl", 4: "3xl", 5: "4xl", 6: "5xl", 7: "6xl"}


def ratio_value(value: str) -> float:
    if value in RATIOS:
        return RATIOS[value]
    r = float(value)
    if r <= 1:
        raise argparse.ArgumentTypeError("ratio must be greater than 1")
    return r


def scale(base: float, ratio: float, down: int, up: int) -> list[tuple[int, float]]:
    """(step, size_px) pairs, rounded to 2 decimals."""
    return [(i, round(base * ratio ** i, 2)) for i in range(-down, up + 1)]


def line_height(size_px: float) -> float:
    """Tighter leading for larger text: ~1.5 for body, ~1.1 for big display text."""
    if size_px <= 18:
        return 1.5
    if size_px <= 24:
        return 1.4
    if size_px <= 36:
        return 1.25
    return 1.1


def fluid_clamp(min_px: float, max_px: float, min_vw: float, max_vw: float, root: float = 16) -> str:
    """CSS clamp() that grows linearly from min_px at min_vw to max_px at max_vw."""
    slope = (max_px - min_px) / (max_vw - min_vw)
    intercept = min_px - slope * min_vw
    return (f"clamp({min_px / root:.4g}rem, {intercept / root:.4g}rem + {slope * 100:.4g}vw, "
            f"{max_px / root:.4g}rem)")


def css(base: float, ratio: float, down: int, up: int, root: float = 16) -> str:
    lines = [":root {"]
    for step, px in scale(base, ratio, down, up):
        name = NAMES.get(step, f"step-{step}")
        lines.append(f"  --font-size-{name}: {px / root:.4g}rem; /* {px:g}px */")
        lines.append(f"  --line-height-{name}: {line_height(px)};")
    lines.append("}")
    return "\n".join(lines)


def css_fluid(base_min: float, base_max: float, r_min: float, r_max: float, down: int, up: int,
              min_vw: float, max_vw: float, root: float = 16) -> str:
    lines = [":root {"]
    for step in range(-down, up + 1):
        lo, hi = base_min * r_min ** step, base_max * r_max ** step
        name = NAMES.get(step, f"step-{step}")
        lines.append(f"  --font-size-{name}: {fluid_clamp(lo, hi, min_vw, max_vw, root)};")
    lines.append("}")
    return "\n".join(lines)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", type=float, default=16.0, help="base size in px (default 16)")
    p.add_argument("--ratio", type=ratio_value, default=1.25)
    p.add_argument("--down", type=int, default=2)
    p.add_argument("--up", type=int, default=5)
    p.add_argument("--fluid", action="store_true", help="emit clamp() values between two viewports")
    p.add_argument("--max-base", type=float, default=18.0)
    p.add_argument("--min-ratio", type=ratio_value, default=1.2)
    p.add_argument("--max-ratio", type=ratio_value, default=1.25)
    p.add_argument("--min-vw", type=float, default=360.0)
    p.add_argument("--max-vw", type=float, default=1280.0)
    a = p.parse_args(argv)
    if a.fluid:
        print(css_fluid(a.base, a.max_base, a.min_ratio, a.max_ratio, a.down, a.up, a.min_vw, a.max_vw))
    else:
        print(css(a.base, a.ratio, a.down, a.up))
    return 0


if __name__ == "__main__":
    sys.exit(main())
