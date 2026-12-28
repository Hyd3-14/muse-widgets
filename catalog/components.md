# Component catalog

Twenty components: eight static, twelve interactive. Every entry lists the
template file, what it is for, and — for interactive components — the exact
state shape it keeps in the `window.hatchWidget` bridge.

Rules that apply to all components:

- Outer container always has 16px padding; headings never touch the edge.
- Colors come only from a theme's role variables (`--pal-*`, see
  [themes.md](themes.md)). Every template inlines exactly one theme
  block — the one flagged **In use** in the theme registry — and puts
  its class on the root element. Color is used when it carries meaning,
  and status is always paired with words, never color alone.
- Separation between surfaces is carried by the theme's outer/inner
  color difference. Components have no borders, except hairline
  dividers drawn in the opposite surface's color inside a card.
- Corner radius is 8px. Spacing is a multiple of 4, with 16 and 24 as
  the defaults. The folded card is the exception: square corners,
  because a rounded corner surviving next to a fold reads as a mistake.
- Derived values (totals, percentages) are computed at render time and are
  never stored in state.

## Icons

Icons are Lucide SVG (lucide-react 1.70.0, ISC) inlined into the
fragment; no package or CDN script is loaded. The full store is
[catalog/icons.jsonl](icons.jsonl) (2,321 icons, built by
`tools/build-icons.py`) and is a lookup store, never a document to read
whole. To use an icon:

1. Pick a name from the role table below. If none fits, run
   `tools/icon.py search <word>` (English keywords, plus the Japanese
   terms in `tools/icon-synonyms.json`) — it prints at most five
   candidate names.
2. Fetch the exact markup with `tools/icon.py get <name...>` and paste
   it unchanged. Never write icon paths from memory.
3. Run the validator: it checks that every `svg.cw-icon` matches the
   store exactly and sits in a container that also carries a text
   label.

Role table (role → name): date `calendar` / schedule `calendar-days` /
time `clock` / duration `timer` / deadline, milestone `flag` / done
`check` / done (emphasis) `circle-check` / verified `badge-check` /
list `list-checks` / information `info` / warning `triangle-alert` /
caution `circle-alert` / error `octagon-x` / next `arrow-right` /
back `arrow-left` / refresh `refresh-cw` / money `wallet` / increase
`trending-up` / decrease `trending-down` / chart `chart-column` /
file `file-text` / folder `folder` / person `user` / people `users` /
place `map-pin` / notification `bell` / mail `mail` / conversation
`message-circle` / settings `settings` / search `search` / idea
`lightbulb` / protection `shield` / lock `lock` / delete `trash-2` /
edit `pencil` / branch `git-branch` / layers `layers` / book
`book-open` / school `graduation-cap`.

Rules: an icon never carries meaning alone — always pair it with a
text label, inside a flex row (a badge or a `.cw-lab` label) so
alignment comes from `align-items: center`. Color comes from
`currentColor`. When an icon outside the role table starts recurring,
add one row to the table; the store already holds every icon.

## Static components

| Component | Template | Use it for |
| --- | --- | --- |
| Card | `templates/card.html` | One self-contained point: a summary, a result, a notice |
| Badge | `templates/badge.html` | A single status word that matters (Recommended, Done, Blocked) |
| Chip row | `templates/chip-row.html` | Attributes at a glance; not for choices |
| Timeline | `templates/timeline.html` | Ordered steps or events with times |
| Progress bar | `templates/progress-bar.html` | Segmented progress, always with counts in words |
| Comparison grid | `templates/comparison-grid.html` | Two to four options side by side with one hero value each |
| Folded card | `templates/folded-card.html` | Nested mini-cards separated by palette color difference instead of borders; the bottom-right corner is cut away and the fold falls inside. Square corners, no border |
| Button row | `templates/button-row.html` | Shared button styling and states |

### Folded card palettes

The folded card uses the same theme system as every other component;
its palettes are the catalog's themes. See [themes.md](themes.md) for
the registry, the role variables, and how to add a variation.

## Interactive components

State is replaced in full on every change (`setState(nextState)`), seeded
with `getState(defaults)`, and re-rendered on the `hatch-widget-state`
event. See [docs/state-bridge.md](../docs/state-bridge.md).

| Component | Template | State shape | Use it for |
| --- | --- | --- | --- |
| Slider + derived value | `templates/slider-linked-value.html` | `{ value: number }` | One quantity the reader wants to sweep while a total follows |
| Segmented control | `templates/segmented-control.html` | `{ selected: string }` | Two to five discrete options with a short explanation each |
| Tabs | `templates/tabs.html` | `{ tab: string }` | Up to four sections whose content all ships in the fragment |
| Interactive chart | `templates/interactive-chart.html` | `{ metric: string }` | Switching the metric of one chart; data embedded, units and period stated |
| Editable checklist | `templates/editable-checklist.html` | `{ checked: string[] }` | Tasks the reader ticks off; the agent reads back what remains |
| Input form | `templates/input-form.html` | `{ fields: {...}, submitted: boolean }` | Up to five short fields; never secrets, payment details, or IDs |
| Calculator | `templates/calculator.html` | `{ <input>: number, ... }` | Several inputs, premises stated up front, one hero result, rounding rule stated |
| Conditional comparison | `templates/conditional-comparison.html` | `{ condition: string }` | A table whose numbers stay fixed while the recommendation moves with the reader's condition |
| Decision matrix | `templates/decision-matrix.html` | `{ verdicts: { [id]: 'adopt' \| 'hold' \| 'reject' } }` | Many candidates that each need an adopt / hold / reject verdict; the tally is derived at render time and read back by the agent |
| Reorder list | `templates/reorder-list.html` | `{ order: string[] }` | Ranking items with up / down buttons (no drag or swipe, which compete with the app's gestures); the agent reads back the final order |
| Pairwise choice | `templates/pairwise-choice.html` | `{ selected: string \| null }` | Exactly two options compared on the same points, where the reader's pick itself is the answer. Use the static comparison grid when no pick is needed |
| Choice picker | `templates/choice-picker.html` | `{ selected: string[] }` | The one selection core: `CONFIG.mode` is `single` (radio behaviour) or `multi` (checkbox behaviour), `CONFIG.presentation` is `grid` (tiles; image-led options add a visual block per option), `list` (full-width rows), or `chips` (short labels). Radio buttons, checkboxes, filter chips and image grids are this core with a different pairing, not separate components. For two to five options with an explanation each, the segmented control is the lighter fit |

## Adding a component

Add a component only when a real conversation needed one and the existing
twenty could not express it. A new entry needs: a template that passes
`tools/validate-widget.py`, a row in this catalog with its state shape, and
a demo section generated by `tools/build-demo.py`.
