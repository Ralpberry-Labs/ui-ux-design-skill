"""Shared color math: hex parsing, WCAG 2.x contrast, and OKLCH <-> sRGB.

Standard library only. OKLab matrices are from Bjorn Ottosson's published
definition of the OKLab color space.
"""
from __future__ import annotations

import math
import re

_HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex(value: str) -> tuple[int, int, int]:
    m = _HEX.match(value.strip())
    if not m:
        raise ValueError(f"not a hex color: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gamma(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def relative_luminance(color: str) -> float:
    r, g, b = (_lin(v / 255) for v in parse_hex(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    """WCAG 2.x contrast ratio, from 1.0 to 21.0."""
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def wcag_levels(ratio: float) -> dict[str, bool]:
    return {
        "AA normal text (4.5)": ratio >= 4.5,
        "AA large text (3.0)": ratio >= 3.0,
        "AA UI components (3.0)": ratio >= 3.0,
        "AAA normal text (7.0)": ratio >= 7.0,
        "AAA large text (4.5)": ratio >= 4.5,
    }


# --- OKLCH ---------------------------------------------------------------

def hex_to_oklch(color: str) -> tuple[float, float, float]:
    r, g, b = (_lin(v / 255) for v in parse_hex(color))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    C = math.hypot(a, bb)
    H = math.degrees(math.atan2(bb, a)) % 360
    return L, C, H


def _oklch_to_linear(L: float, C: float, H: float) -> tuple[float, float, float]:
    a = C * math.cos(math.radians(H))
    b = C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s,
    )


def _in_gamut(rgb: tuple[float, float, float], eps: float = 1e-4) -> bool:
    return all(-eps <= c <= 1 + eps for c in rgb)


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Convert OKLCH to sRGB hex, reducing chroma until the color fits the sRGB gamut."""
    L = min(max(L, 0.0), 1.0)
    lo, hi = 0.0, max(C, 0.0)
    if not _in_gamut(_oklch_to_linear(L, hi, H)):
        for _ in range(30):
            mid = (lo + hi) / 2
            if _in_gamut(_oklch_to_linear(L, mid, H)):
                lo = mid
            else:
                hi = mid
        C = lo
    rgb = _oklch_to_linear(L, C, H)
    return to_hex(tuple(round(min(max(_gamma(min(max(c, 0.0), 1.0)), 0.0), 1.0) * 255) for c in rgb))
