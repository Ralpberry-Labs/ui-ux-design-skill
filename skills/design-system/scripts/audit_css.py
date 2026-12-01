#!/usr/bin/env python3
"""Find design-system drift in CSS, SCSS, JSX/TSX, Vue, Svelte and HTML files.

Reports:
  - raw color literals (hex, rgb(), hsl()) outside token definitions
  - font sizes not on the type scale
  - spacing values (margin, padding, gap, inset) not on the spacing grid
  - z-index values that are not on a small allowed list
  - !important usage
  - focus outlines removed without a visible replacement in the same rule

Usage:
    python3 audit_css.py src/ [--grid 4] [--font-sizes 12,14,16,18,20,24,30,36,48]
Exit code 1 when any issue is found, so it can gate CI.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

EXTS = {".css", ".scss", ".less", ".jsx", ".tsx", ".vue", ".svelte", ".html"}
COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|rgba|hsl|hsla)\(")
TOKEN_DEF = re.compile(r"^\s*--[\w-]+\s*:")
FONT_SIZE = re.compile(r"font-size\s*:\s*(-?\d*\.?\d+)(px|rem)\b")
SPACING = re.compile(
    r"\b(?:margin|padding|gap|row-gap|column-gap|inset|top|right|bottom|left)(?:-[a-z]+)?\s*:\s*([^;{}\"']+)")
LENGTH = re.compile(r"(-?\d*\.?\d+)(px|rem)\b")
Z_INDEX = re.compile(r"z-index\s*:\s*(-?\d+)")
OUTLINE_NONE = re.compile(r"outline\s*:\s*(?:none|0)\b")
FOCUS_REPLACEMENT = re.compile(r"box-shadow|outline\s*:\s*(?!none|0)\S|border(?:-color)?\s*:")


@dataclass
class Issue:
    path: str
    line: int
    kind: str
    detail: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: [{self.kind}] {self.detail}"


def _px(value: float, unit: str, root: float = 16) -> float:
    return value * root if unit == "rem" else value


def audit_text(text: str, path: str, *, grid: int = 4, font_sizes: set[float] | None = None,
               z_allowed: set[int] | None = None) -> list[Issue]:
    font_sizes = font_sizes or {12, 14, 16, 18, 20, 24, 30, 36, 48, 60}
    z_allowed = z_allowed or {-1, 0, 1, 10, 20, 30, 40, 50, 100, 1000}
    issues: list[Issue] = []
    lines = text.splitlines()
    for n, line in enumerate(lines, start=1):
        code = re.sub(r"/\*.*?\*/", "", line)
        if path.endswith((".jsx", ".tsx")):
            code = code.split("//")[0]
        for decl in re.split(r"[;{}]", code):
            if COLOR.search(decl) and not TOKEN_DEF.match(decl):
                issues.append(Issue(path, n, "raw-color", "use a color token instead of a literal"))
                break
        for m in FONT_SIZE.finditer(code):
            px = _px(float(m.group(1)), m.group(2))
            if round(px, 2) not in font_sizes:
                raw = m.group(1) + m.group(2)
                shown = raw if m.group(2) == "px" else f"{raw} ({px:g}px)"
                issues.append(Issue(path, n, "font-size", f"{shown} is not on the type scale"))
        for m in SPACING.finditer(code):
            for v in LENGTH.finditer(m.group(1)):
                px = abs(_px(float(v.group(1)), v.group(2)))
                if px not in (0, 1) and px % grid:
                    issues.append(Issue(path, n, "spacing", f"{v.group(0)} is not a multiple of {grid}px"))
        for m in Z_INDEX.finditer(code):
            if int(m.group(1)) not in z_allowed:
                issues.append(Issue(path, n, "z-index", f"z-index {m.group(1)} is not in the layering scale"))
        if "!important" in code:
            issues.append(Issue(path, n, "important", "avoid !important; fix specificity instead"))
    # focus: look at each CSS rule block containing :focus
    for block in re.finditer(r"([^{}]*:focus[^{}]*)\{([^{}]*)\}", text):
        body = block.group(2)
        if OUTLINE_NONE.search(body) and not FOCUS_REPLACEMENT.search(OUTLINE_NONE.sub("", body)):
            n = text.count("\n", 0, block.start(2)) + 1
            issues.append(Issue(path, n, "focus", "focus outline removed without a visible replacement"))
    return issues


def iter_files(paths: list[Path]):
    for p in paths:
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.suffix in EXTS and "node_modules" not in f.parts and f.is_file():
                    yield f


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", type=Path)
    ap.add_argument("--grid", type=int, default=4)
    ap.add_argument("--font-sizes", default="12,14,16,18,20,24,30,36,48,60")
    a = ap.parse_args(argv)
    sizes = {float(s) for s in a.font_sizes.split(",") if s}
    all_issues: list[Issue] = []
    for f in iter_files(a.paths):
        all_issues += audit_text(f.read_text(encoding="utf-8", errors="replace"), str(f), grid=a.grid, font_sizes=sizes)
    for issue in all_issues:
        print(issue)
    counts: dict[str, int] = {}
    for i in all_issues:
        counts[i.kind] = counts.get(i.kind, 0) + 1
    print("No issues found." if not all_issues else "Summary: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 1 if all_issues else 0


if __name__ == "__main__":
    sys.exit(main())
