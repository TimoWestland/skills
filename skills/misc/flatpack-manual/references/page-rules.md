# Page rules

Read when writing `spec.md` (which pages, which steps go solo) and when reviewing the rendered
pages. `build_manual.py` enforces the layout; this file explains it so the spec fits it.

## Page order

Optional pages are dropped when they would be empty.

| # | Page | Content | When |
|---|---|---|---|
| 1 | Cover | Title in caps (42pt, letter spacing 0.06em) at the top. End-result illustration full width, centered in the rest of the page. No page number. | always |
| 2 | Specifications + alerts | `specs_title` (optional), one table per product, a phase overview when there are 2+ phases, then the alerts. A page holds 24 rows (an alert counts as 3); more content continues on the next page, long tables split. The phase overview is on the first of these pages. | specs or alerts exist |
| 3 | Tools and required items | Title, overview illustration with the characters, names line, optional groups (e.g. "only for X") with their own small illustration. Parts and materials are not here. | always |
| 4 | Hazards | One pair per page: "don't" above, "do" below. The template draws the big cross on "don't" and a check marker on "do". | a hazard exists |
| 5 | Materials | Optional title, illustration of the raw materials with sizes and counts as on-image labels. | raw materials |
| 6 | Parts | Illustration only, full width, centered, no title, no text. Letters (A, B, C) and counts ("2x") are on-image labels. | parts exist |
| 7 | Phase cover | Phase title at the top (not caps, 30pt), end-of-phase illustration full width. No page number. | phase has a title |
| 8 | Steps | See below. | always |

## Footer

Page number only. Physical page index; right on odd pages, left on even pages; none on the
cover and phase covers (they still count).

## Steps

- Step number top-left, 30pt bold. Numbering starts at 1 in each phase. No phase prefix.
- Text is optional. When the illustration is clear, give none.
  - Primary line: one sentence with a verb, bold 12pt ("Drill the holes 50 mm deep.").
  - Secondary line: a tip, condition or warning, regular 10.5pt.
  - Only a primary line: it is vertically centered on the step number.
- Illustration: as wide as the page allows for its aspect ratio (target 90% of the width).
- Two steps per page by default, each about half the page height.
- Solo (`"solo": true`) when the step is:
  - critical or safety-relevant (lifting the product, a pull test, locking screws);
  - error-prone (measuring the height, choosing a drill setting);
  - very detailed (an exploded view with several parts);
  - easier to read without a neighbour (the last step, a large overview).
  On a solo page the illustration sits 10 mm below the step header, not centered.
- A non-solo step before a solo step sits alone in the top half of its page. That is fine.

## Forks

A step that tests something or asks for a choice is followed by its outcomes as lettered
steps with the same number: `7a`, `7b`. Each outcome:
- has `outcome: "ok"` (check marker) or `"stop"` (cross marker), drawn by the template;
- says where to go in its primary text ("Solid → continue with step 9.") and sets `goto`;
- does not draw its own check or cross in the illustration.

The branch not taken is simply skipped by the reader. A route choice (build option A or B)
works the same way: the choice step, then `a`/`b` outcome steps pointing to the first step of
each route.

## Phases

Use one phase unless that fails. Use phases when a group of steps produces something the rest
depends on (a template, a sub-assembly), or when the manual has more than about 30 steps.
A single-phase manual has one phase with an empty title: no phase cover.

## Text rules

- Language: the manual language for every word, including on-image labels.
- Numbers and units as in the research (`Ø 6 mm`, `4,5×50` in Dutch, `4.5×50` in English).
- Bold in alerts with `**double stars**`; no other markup.
- After any renumbering, update every "step N" reference: in steps, alerts and the phase
  overview.
