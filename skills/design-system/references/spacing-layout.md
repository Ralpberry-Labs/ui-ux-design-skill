# Spacing and layout

## Spacing scale
Base unit 4px. A practical scale:

| Token | Value | Typical use |
| --- | --- | --- |
| `--space-1` | 4px | icon-to-label gap, tight inline spacing |
| `--space-2` | 8px | between related controls, small padding |
| `--space-3` | 12px | input padding, compact list items |
| `--space-4` | 16px | default padding, gap between form fields |
| `--space-6` | 24px | card padding, gap between groups |
| `--space-8` | 32px | section spacing in apps |
| `--space-12` | 48px | large section spacing |
| `--space-16` | 64px | page sections on marketing pages |
| `--space-24` | 96px | hero and footer breathing room |

Rules:
- **Inner spacing smaller than outer spacing.** A card's padding is smaller than the gap between cards' groups.
- Use `gap` on flex and grid containers instead of margins on children.
- Vertical rhythm: keep spacing between text blocks on the scale too.
- Dense UIs (tables, admin) can use the lower half of the scale; marketing pages the upper half. Do not mix densities within one component.

`scripts/audit_css.py --grid 4` flags spacing values that are off the grid (1px hairlines and 0 are allowed).

## Layout
- **Mobile first.** Start at 320px wide, then add breakpoints where the content breaks, not at device widths. Common starting points: 640px, 768px, 1024px, 1280px.
- **Content width.** Center main content with a max width (about 1200 to 1280px for apps, about 65ch for reading) and side padding of at least 16px on phones.
- **Grids.** A 12-column grid is flexible; for most app layouts, CSS grid with named areas or `grid-template-columns: repeat(auto-fill, minmax(16rem, 1fr))` for card lists is simpler.
- **Alignment.** Few, strong alignment lines. Labels and inputs share a left edge; numbers right-align.
- **Fixed headers** take vertical space on phones; keep them short or let them hide on scroll.

## Common page patterns
- **Sidebar + content:** sidebar 240 to 280px, collapses to a drawer below about 1024px.
- **Settings:** a vertical list of sections with a heading, short description, and controls; save actions near the content they save.
- **Dashboard:** most important metric top-left, three to five summary cards, then detail. Avoid more than about seven cards above the fold.
- **Forms:** single column, labels above inputs, related fields grouped with a heading, primary action at the end aligned with the fields.
- **Tables on mobile:** either horizontal scroll inside a container with a visible hint, or a stacked card layout per row.

## Z-index layering
Use a short named scale instead of arbitrary numbers:
`--z-base: 0; --z-dropdown: 10; --z-sticky: 20; --z-overlay: 30; --z-modal: 40; --z-toast: 50;`
