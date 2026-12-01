# Typography

## Choosing fonts
- **Default to the platform's system UI stack** for apps and dashboards: fast, familiar, no loading flash.
  `font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;`
- If the brand needs a web font, use one family with variable weights, self-host it or load only the weights you use, and set `font-display: swap`.
- A second family (serif or display) is optional, used only for large headings or long-form reading.
- For code, use a monospace stack: `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.

## Scale
A modular scale multiplies a base size by a ratio. Typical choices:

| Use | Base | Ratio |
| --- | --- | --- |
| Dense apps, dashboards | 14 to 16px | 1.125 to 1.2 |
| General apps, docs | 16px | 1.2 to 1.25 |
| Marketing, editorial | 16 to 18px | 1.25 to 1.333 |

Round results to whole pixels (or to the nearest 2px for large sizes) so they look intentional. Most products need: caption (12 to 14), body (16), body large (18), and three to four heading sizes.

Generate one with `scripts/type_scale.py`. For responsive headings, use `--fluid` to get `clamp()` values that grow between two viewport widths instead of jumping at breakpoints. Keep body text fixed or nearly fixed; only headings need to grow much.

Use `rem` for font sizes so user browser settings are respected.

## Line height and length
- Body: 1.4 to 1.6. Headings: 1.1 to 1.3. Larger text needs tighter leading.
- Line length for reading: 45 to 75 characters. `max-width: 65ch` on paragraphs is a good default.
- Paragraph spacing roughly equal to the line height (for example `margin-block: 0 1em`).

## Weight and emphasis
- Two weights cover most UI: regular (400) and semibold (600). Add bold (700) only for display headings.
- Emphasize with weight or color, not with underline (reserve underline for links) and not with all caps for long text.
- Small uppercase labels need a little letter spacing (`0.04em` to `0.08em`).

## Numbers and data
- Use tabular figures in tables, prices and counters so digits line up: `font-variant-numeric: tabular-nums;`.
- Right-align numeric columns; left-align text columns.

## Common mistakes
- Too many sizes (every component picking its own). Fix: map everything to the scale.
- Grey body text that fails contrast. Body text should usually be the darkest neutral, or one step lighter.
- Centered multi-line paragraphs. Fix: left-align anything longer than two lines.
- Headings that are bigger but not visibly stronger. Pair size with weight.
