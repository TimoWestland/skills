# Review checklist

Read at workflow step 6. Review the **rendered pages** (`render_pages.py`), not the HTML or
`manual.json`. In refined mode also zoom into each illustration (crop the area and view it).

## 1. Against the spec

- Every page in `spec.md` exists, in order; no extra pages.
- Every step in `spec.md` exists with its image; solo/pair as planned.
- Optional pages left out only when empty.

## 2. Steps and logic

- No missing steps: a reader can go from the parts to the end result without guessing.
- Order is possible: nothing is used before it is made, mounted or bought.
- Every "step N" reference (in steps, alerts, the phase overview) points to the right step,
  also after renumbering.
- Every fork: each outcome has a marker and a `goto`; both routes reach the end.
- Numbers match the research: sizes, counts ("4x" in the image = 4 in the text), part letters.
- Every hazard from `research.md` is on a hazard page, in an alert or in a step.
- Electrical or gas job: all four mandatory items from `hazard-patterns.md` are present, in
  every mode: the licensed-installer alert first in the alerts, an isolate step, a verify step
  (voltage tester right after isolating / leak spray after reconnecting), and a hazard pair. A manual without them does not ship.

## 3. Language

- The whole manual and all on-image labels in the manual language.
- Spelling and grammar. Primary lines are one sentence with a verb.
- The same word for the same thing everywhere (plate A stays "plate A").

## 4. Illustrations: known errors

Look for each of these in every image:

- **Anatomy:** a floating hand, an arm not connected to a shoulder, two right arms, the wrong
  hand (back of the hand where the palm should be), wrong finger count.
- **Overlay order:** something drawn behind what should be in front (an arrow behind the
  screwdriver it turns around).
- **Tools used wrongly:** saw teeth pointing out of the cut, saw handle on the wrong side,
  saw along the workpiece instead of across, drill not square to the surface.
- **Arrows:** pointing the wrong way (peeling a film is away from the surface), an arrow that
  adds nothing or confuses.
- **Mechanics:** a part going into the wrong slot or hole; a hook that does not hook.
- **Consistency:** a recurring object that changes between images (compartments, doors,
  shape of a bracket); a character whose clothes change.
- **Style drift:** markers or loupes that differ from the others; a drawn cross or check
  (the page draws those, so remove it).
- **Loupes:** a loupe that shows the wrong spot or adds no detail.
- **Text in the image:** labels not in the brief, wrong language, misspelled labels.

Fix by an edit with a correction block (see `illustration-briefs.md`). Never patch text in a
bitmap: regenerate with a corrected prompt. Refined mode: up to 2 fix rounds per image, then
show the user the best version and ask. Basic mode: fix only images that show a step wrongly
or unsafely.

## 5. Text reduction

For each step, drop the primary and/or secondary line when the illustration already shows it.
Keep a line when it carries:
- a condition or a fork target ("Solid → continue with step 9.");
- a number, size or setting not drawn in the image;
- a safety warning;
- an instruction the image cannot show (a time, a sound, "do not force").

## 6. Layout

- No text overflow or cut-off image; footer numbers right on odd, left on even pages.
- Cover and phase covers without a number.
- Illustrations not tiny: if a pair page makes an image unreadable, make one step solo.
