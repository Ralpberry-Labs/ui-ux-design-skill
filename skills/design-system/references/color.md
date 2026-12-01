# Color

## Palette structure
Build three layers:

1. **Ramps** (raw values): neutral, brand, and semantic ramps (green, amber, red, blue), each with steps 50 to 950. Generate brand ramps with `scripts/palette.py`, which works in OKLCH so steps look evenly spaced.
2. **Semantic tokens** (what components use): `--color-bg`, `--color-surface`, `--color-surface-raised`, `--color-text`, `--color-text-muted`, `--color-border`, `--color-primary`, `--color-primary-hover`, `--color-on-primary`, `--color-focus`, `--color-danger`, `--color-success`, `--color-warning`.
3. **Component tokens** (optional, for large systems): `--button-primary-bg: var(--color-primary)`.

Components reference semantic tokens, never ramp steps directly. That is what makes dark mode and rebranding a one-file change.

## Proportions
Most of a screen is neutral. A rough guide: about 60 to 70 percent background and surfaces, 20 to 30 percent text and borders, under 10 percent brand and semantic color. If everything is colorful, nothing stands out.

## Contrast requirements (WCAG 2.2 AA)
| Element | Minimum ratio |
| --- | --- |
| Body and UI text | 4.5:1 |
| Large text (24px+, or about 18.66px+ bold) | 3:1 |
| Icons that convey meaning, input borders, focus indicators, chart lines | 3:1 against adjacent colors |
| Disabled controls and pure decoration | No requirement (but keep them legible) |

Check every new pair with `scripts/contrast.py`. Common traps:
- Placeholder text and "muted" grey often fail on white. Placeholders are not labels anyway.
- White text on mid-tone brand colors (step 500) frequently fails; use step 600 or 700 for filled buttons.
- Text over images needs an overlay or a solid backing.

## Dark mode
- Do not just invert. Use dark grey surfaces (not pure black) and slightly desaturated brand colors.
- Express elevation with lighter surfaces rather than shadows, which barely show on dark backgrounds.
- Re-check contrast; a color that passes on white may fail on dark grey and vice versa.
- Implement by swapping semantic tokens under `@media (prefers-color-scheme: dark)` and/or a `[data-theme="dark"]` attribute.
- Set `color-scheme: light dark;` so native controls and scrollbars match.

## Meaning
- Red means danger or error, green success, amber warning, blue information. Do not use red for decoration.
- Always pair status color with an icon or text label for people with color vision deficiencies.
- In charts, choose colors that differ in lightness as well as hue, and label series directly where possible.
