# Components

## Buttons
- Variants: primary (one per section), secondary, tertiary/ghost, destructive. Do not invent more.
- Labels are verbs that say what happens: "Save changes", "Delete project", not "OK" or "Submit".
- Minimum height about 40px on desktop, 44px on touch devices; horizontal padding about 16px.
- States: default, hover, active, focus-visible, disabled, loading. Loading keeps the width stable (spinner plus label or a fixed width) and blocks repeat clicks.
- Destructive actions ask for confirmation or offer undo; prefer undo when it is possible.

## Forms
- Labels above inputs, always visible. Placeholders are hints, not labels.
- Mark optional fields ("optional") rather than every required field, when most are required.
- Validate on blur or submit, not on every keystroke for fields the user has not finished.
- Error messages sit under the field, say what is wrong and how to fix it ("Enter a date after today"), are linked with `aria-describedby`, and use more than color.
- Use the right input types (`email`, `tel`, `number` only for real quantities, `date`) and `autocomplete` attributes.
- Group related fields with a heading or `fieldset`/`legend`.

## Tables and lists
- Header row with clear labels and units. Numbers right-aligned with tabular figures.
- Row height 40 to 48px for scanning; zebra striping or dividers, not both.
- Sorting, filtering and pagination controls placed consistently; show the current sort.
- Bulk actions appear when rows are selected, near the table.

## Navigation
- Show where the user is (current page indicator with `aria-current="page"`).
- Primary navigation has five to seven items at most; group the rest.
- Breadcrumbs for deep hierarchies; a back link for single-level detail pages.

## Feedback
- Inline messages for errors tied to content; toasts only for brief, non-critical confirmations, and never for errors the user must act on.
- Toasts stay at least about 5 seconds, can be dismissed, and are announced via a live region.
- Long operations show progress (determinate when you know it).

## Empty, loading and error states
- **Empty:** explain what will appear here and give the main next action ("No invoices yet. Create your first invoice").
- **Loading:** skeletons matching the final layout for content; spinners only for short waits or small areas. Avoid layout shift when content arrives.
- **Error:** say what happened in plain words, keep the user's input, and offer retry or a way out.

## Cards and surfaces
- One consistent padding (often 16 or 24px), radius and border/shadow treatment for all cards.
- Do not nest cards inside cards; use spacing or dividers inside.

## Icons
- One icon set, one stroke width, consistent sizes (16, 20, 24px).
- Icon-only buttons need an accessible name and usually a tooltip.
