# Illustration briefs and the image backend

Read before writing any prompt file and before calling the image backend.

## Files

One prompt file per image: `flatpack/<slug>/prompts/NN-<name>.md`. It is the full, final
prompt and the record of how the image was made. Never put a brief only in a command line.
Names: `00-cover`, `01-tools`, `02-<group>`, `03-dont-<hazard>`, `03-do-<hazard>`,
`04-materials`, `05-parts`, `p1-cover`, `s01`, `s07a` (phase 2 steps: `p2-s01`).
Fixes go to a new file `NN-<name>-fix.md`; the old image is kept as `NN-<name>-v1.png`.

## Prompt structure

Each prompt file has, in this order:

1. **Style block** (copy exactly):

   > A single standalone illustration for an instruction manual. Not an infographic, no title,
   > no heading, no border, no frame. Pure black and white: thin, even black lines on a white
   > background, light grey fills only for emphasis, dark grey only for screens. Slight
   > three-quarter perspective, no shadows, no colour. Details that are too small to see are
   > repeated, magnified, in a round loupe circle with a pointed tail to the spot in the main
   > drawing. Almost no text: only quantities ("4x"), dimensions, part letters and symbols,
   > exactly as given between quotes, and nothing else. Follow the line style of the attached
   > style reference.

2. **Characters** (only when people appear; copy exactly):

   > Characters: two original adult handymen, not existing cartoon characters, drawn as in the
   > attached character sheet. Handyman A wears a cap with a visor and dungarees with a pencil
   > in the chest pocket. Handyman B has short dark hair, round glasses, a short beard and
   > dungarees. Both wear a jumper under the dungarees and work boots. Normal adult
   > proportions, simple friendly faces, two arms and two hands each, five fingers per hand.

3. **Subject**: what the image shows, as concrete as a parts list. Name the view (front,
   side, top, three-quarter), what each hand holds and which hand, the direction of every
   arrow ("curved arrow clockwise around the screwdriver shaft, in front of it"), where the
   loupe points and what it shows.

4. **Labels**: the exact on-image text in quotes, in the manual language
   (`"4x"`, `"Ø6"`, `"123 cm"`). Write "No other text." at the end.

5. **References line**: which attached image is what, by position
   ("Attached image 1: style reference. Attached image 2: the TV cabinet, copy it exactly.").

## Rules for the subject

- One action per step image. Show the moment of the action, not before and after.
- Hazard "don't" image: show the wrong action only. **Never draw a cross**; the page draws it.
- Hazard "do" image and fork outcomes: **never draw a check or cross circle**.
- Tools image: all tools as separate line drawings in a neat grid, Handyman A pointing at
  them with the arm on the tool side, Handyman B beside him. Leave space between the figures
  and the tools.
- Parts image: every part with its letter and count; parts not to use are crossed out
  in the drawing (this is a label, not a hazard cross).
- Tools must be used correctly: saw teeth into the cut, saw handle in line with the blade and
  across the workpiece, drill bit into the wall at 90°, screwdriver tip in the screw head.
- Arrows: rotation arrows go around the tool, in front of it; movement arrows point the way
  the part moves (a peeled film moves away from the surface).
- Use a loupe only when it shows a detail the main drawing cannot. No loupe that repeats the
  whole scene.

## Canonical references (consistency)

Before the batch, generate one image for every object that appears in 2 or more images
(the product, a cabinet, a bracket, a wall plate) and, when people appear, use the bundled
`assets/style-refs/character-sheet.png`. Every later brief that shows that object attaches
its canonical image and says "copy it exactly: same number of compartments, doors, legs...".
Attach the style reference to every image. The backend reliably takes 2 references per call;
use at most 3.

## Calling the backend

Pick the backend once per manual; the first match wins:

1. The user names a backend → use it.
2. The agent has a native image tool (Codex `imagegen`, Cursor `GenerateImage`, Hermes
   `image_generate`, ...) → use it.
3. The `codex` CLI is on `PATH` and logged in (`codex login status`) → `codex exec` (below).
4. The `baoyu-image-gen` skill is installed → use it with its `--ref` option.
5. None → stop and tell the user these options.

Two rules for every backend:
- **Raster only.** Never draw an illustration with SVG, HTML, canvas or other code.
- **No text patching.** Never cover or rewrite text inside a generated image with an overlay
  or image editing code; regenerate from a corrected prompt.

(Backend order and rules adapted from baoyu-infographic by Jim Liu, MIT; see `NOTICE`.)

Then send each prompt file to the resolved backend yourself.

**Codex CLI** (`codex exec`, the common case without a native image tool):

```bash
codex exec --skip-git-repo-check --sandbox workspace-write -C "$WORK" \
  "Use your image generation tool to create exactly one raster image (landscape 4:3) from the prompt in the file prompts/NAME.md (read it). Attached image 1 is the style reference. Attached image 2 is CANONICAL-OBJECT. Save the generated PNG to $WORK/images/raw/NAME.png. Do not draw it with code. Reply only with the saved path." \
  -i "$STYLE_REF" -i "$WORK/images/raw/CANONICAL.png" </dev/null > "$WORK/logs/NAME.log" 2>&1
```

Edit (fix) an existing image:

```bash
codex exec --skip-git-repo-check --sandbox workspace-write -C "$WORK" \
  "Use your image generation tool to edit the first attached image (NAME.png) into a corrected raster image (landscape 4:3), following the prompt in prompts/NAME-fix.md (read it, especially the Correction section). Any further attached image is a reference only. Keep everything else as close to the first attached image as possible. Save the PNG to $WORK/images/raw/NAME.png. Do not draw with code. Reply only with the saved path." \
  -i "$WORK/images/raw/NAME-v1.png" [-i "$CANONICAL"] </dev/null
```

**Other backends** (native `imagegen`, Cursor `GenerateImage`, `baoyu-image-gen`): same
prompt file, same references, same output path, using that tool's reference parameter.

Operation:
- Always `</dev/null` for `codex exec`.
- Success = the output file exists and is non-empty. Retry once, then report the failure.
- Skip images whose output already exists, so an interrupted batch resumes.
- Run 3 images in parallel at most. Expect 1 to 2 minutes per image.
- Correction block for fixes: append to a copy of the original prompt:

  ```
  Correction (edit of the attached image NAME-v1.png; keep everything else the same):
  - <one concrete change per line, naming body side, hand, direction or count>
  ```

After generation, run `python3 <skill>/scripts/prep_images.py images/raw/* --out images` and point
`manual.json` at the JPEGs.
