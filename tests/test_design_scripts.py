import io
import re
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "design-system"
sys.path.insert(0, str(SKILL / "scripts"))

import audit_css  # noqa: E402
import contrast  # noqa: E402
import palette  # noqa: E402
import type_scale  # noqa: E402
from colorlib import contrast_ratio, hex_to_oklch, oklch_to_hex, parse_hex  # noqa: E402


class ColorTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_hex("#fff"), (255, 255, 255))
        self.assertEqual(parse_hex("2563EB"), (37, 99, 235))
        with self.assertRaises(ValueError):
            parse_hex("#ggg")

    def test_known_contrast_values(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#ffffff"), 21.0, places=2)
        self.assertAlmostEqual(contrast_ratio("#ffffff", "#ffffff"), 1.0, places=2)
        self.assertAlmostEqual(contrast_ratio("#777777", "#ffffff"), 4.48, places=2)
        self.assertEqual(round(contrast_ratio("#6b7280", "#fff"), 2), round(contrast_ratio("#fff", "#6b7280"), 2))

    def test_oklch_round_trip(self):
        for color in ("#2563eb", "#16a34a", "#dc2626", "#777777", "#000000", "#ffffff"):
            L, C, H = hex_to_oklch(color)
            back = parse_hex(oklch_to_hex(L, C, H))
            for a, b in zip(parse_hex(color), back):
                self.assertLessEqual(abs(a - b), 1, color)

    def test_white_lightness(self):
        L, C, _ = hex_to_oklch("#ffffff")
        self.assertAlmostEqual(L, 1.0, places=3)
        self.assertLess(C, 1e-3)

    def test_gamut_mapping_stays_valid(self):
        hx = oklch_to_hex(0.7, 0.4, 145)  # far outside sRGB
        self.assertRegex(hx, r"^#[0-9a-f]{6}$")


class ContrastCliTests(unittest.TestCase):
    def test_suggestion_passes_target(self):
        s = contrast.suggest("#9ca3af", "#ffffff", 4.5)
        self.assertIsNotNone(s)
        self.assertGreaterEqual(contrast_ratio(s, "#ffffff"), 4.5)

    def test_exit_codes(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(contrast.main(["#000", "#fff"]), 0)
            self.assertEqual(contrast.main(["#ccc", "#fff"]), 1)


class TypeScaleTests(unittest.TestCase):
    def test_scale_values(self):
        s = dict(type_scale.scale(16, 1.25, 2, 3))
        self.assertEqual(s[0], 16.0)
        self.assertEqual(s[1], 20.0)
        self.assertEqual(s[3], 31.25)
        self.assertEqual(s[-1], 12.8)

    def test_named_ratio_and_css(self):
        self.assertEqual(type_scale.ratio_value("perfect-fourth"), 1.333)
        out = type_scale.css(16, 1.25, 0, 1)
        self.assertIn("--font-size-base: 1rem;", out)
        self.assertIn("--font-size-lg: 1.25rem;", out)

    def test_fluid_clamp_endpoints(self):
        expr = type_scale.fluid_clamp(16, 20, 400, 1200)
        m = re.match(r"clamp\(([\d.]+)rem, ([\d.-]+)rem \+ ([\d.]+)vw, ([\d.]+)rem\)", expr)
        lo, intercept, vw, hi = (float(x) for x in m.groups())
        self.assertEqual((lo, hi), (1.0, 1.25))
        at = lambda width: intercept * 16 + vw / 100 * width  # noqa: E731
        self.assertAlmostEqual(at(400), 16, places=2)
        self.assertAlmostEqual(at(1200), 20, places=2)


class PaletteTests(unittest.TestCase):
    def test_ramp_is_monotonic_in_lightness(self):
        r = palette.ramp("#2563eb")
        self.assertEqual([s for s, _ in r], palette.STEPS)
        lightness = [hex_to_oklch(h)[0] for _, h in r]
        self.assertEqual(lightness, sorted(lightness, reverse=True))

    def test_dark_steps_carry_text_on_white(self):
        r = dict(palette.ramp("#2563eb"))
        self.assertGreaterEqual(contrast_ratio(r[700], "#ffffff"), 4.5)
        self.assertLess(contrast_ratio(r[100], "#ffffff"), 1.5)


class AuditTests(unittest.TestCase):
    def kinds(self, css, path="a.css", **kw):
        return [i.kind for i in audit_css.audit_text(css, path, **kw)]

    def test_flags_drift(self):
        css = """.a { color: #ff0000; font-size: 15px; padding: 10px 16px; z-index: 9999; }
.b:focus { outline: none; }
.c { margin: 0 !important; }"""
        kinds = self.kinds(css)
        for k in ("raw-color", "font-size", "spacing", "z-index", "focus", "important"):
            self.assertIn(k, kinds)

    def test_clean_css_passes(self):
        css = """:root { --color-text: #0f172a; }
.a { color: var(--color-text); font-size: 1rem; padding: 8px 16px; gap: 1.5rem; z-index: 10; }
.b:focus-visible { outline: none; box-shadow: 0 0 0 2px var(--color-focus); }
.c { border: 1px solid var(--color-border); margin: 0; }"""
        self.assertEqual(self.kinds(css), [])

    def test_custom_grid(self):
        self.assertEqual(self.kinds(".a { padding: 10px; }", grid=5), [])

    def test_starter_tokens_only_use_scale(self):
        text = (SKILL / "assets" / "tokens.css").read_text()
        kinds = self.kinds(text, "tokens.css")
        # The reduced-motion block legitimately uses !important; nothing else should be flagged.
        self.assertEqual(set(kinds), {"important"})


class StarterTokenContrastTests(unittest.TestCase):
    """The starter tokens must meet WCAG AA for their main text pairs in both themes."""

    def setUp(self):
        text = (SKILL / "assets" / "tokens.css").read_text()
        self.raw = dict(re.findall(r"(--color-[\w-]+):\s*(#[0-9a-f]{6})", text))
        root_block = text.split("@media (prefers-color-scheme: dark)")[0]
        dark_block = text.split(':root[data-theme="dark"]')[1].split("}")[0]
        self.light = dict(re.findall(r"(--color-[\w-]+):\s*var\((--color-[\w-]+)\)", root_block))
        self.dark = dict(re.findall(r"(--color-[\w-]+):\s*var\((--color-[\w-]+)\)", dark_block))

    def resolve(self, theme, token):
        return self.raw[theme[token]]

    def check_theme(self, theme):
        pairs = [("--color-text", "--color-bg", 4.5), ("--color-text", "--color-surface", 4.5),
                 ("--color-text-muted", "--color-bg", 4.5), ("--color-text-muted", "--color-surface", 4.5),
                 ("--color-on-primary", "--color-primary", 4.5), ("--color-primary", "--color-bg", 4.5),
                 ("--color-danger", "--color-bg", 4.5), ("--color-success", "--color-bg", 4.5),
                 ("--color-warning", "--color-bg", 4.5), ("--color-focus", "--color-bg", 3.0)]
        for fg, bg, target in pairs:
            ratio = contrast_ratio(self.resolve(theme, fg), self.resolve(theme, bg))
            self.assertGreaterEqual(ratio, target, f"{fg} on {bg}: {ratio:.2f}")

    def test_light_theme(self):
        self.check_theme(self.light)

    def test_dark_theme(self):
        self.check_theme(self.dark)


class SkillFormatTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text()
        fm = text.split("---")[1]
        name = re.search(r"^name:\s*(.+)$", fm, re.M).group(1).strip()
        desc = re.search(r"^description:\s*(.+)$", fm, re.M).group(1).strip()
        self.assertEqual(name, SKILL.name)
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertLessEqual(len(desc), 1024)
        self.assertIn("Use when", desc)
        self.assertLess(len(text.splitlines()), 500)

    def test_referenced_files_exist(self):
        text = (SKILL / "SKILL.md").read_text()
        for ref in set(re.findall(r"`((?:scripts|references|assets)/[\w.-]+)`", text)):
            self.assertTrue((SKILL / ref).is_file(), ref)


if __name__ == "__main__":
    unittest.main()
