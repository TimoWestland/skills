---
name: flatpack-manual
description: Researches a physical job and creates an IKEA-style illustrated instruction manual as a PDF, with a cover, specs, tools, do and don't hazard pages, parts, and numbered step illustrations. Use when the user asks for an IKEA-style manual, assembly instructions, a how-to or repair manual, a build guide for furniture, a wall mount, a bike, a car part, an appliance or a DIY project, or a better version of a bad manual, for example "make a manual for mounting my TV", "instructions to replace my bike chain", "the manual for this cabinet is useless, make a clear one". Also triggered by /flatpack-manual. Do not use for infographics, for reading or explaining an existing manual, or for software and on-screen tasks.
license: MIT
compatibility: Needs Python 3.10+ with Pillow and pypdfium2, Google Chrome or Chromium (or WeasyPrint) to print the PDF, and the baoyu-infographic skill with an image backend it can resolve (Codex CLI, a native image tool, or baoyu-image-gen). Web search helps the research step.
metadata:
  version: 0.1.0
  dependencies: baoyu-infographic
---

# flatpack-manual

Turn a short description of a physical job into an illustrated, mostly wordless manual as a
PDF. Illustrations lead; text appears only where a drawing cannot carry the step.

Not affiliated with or endorsed by IKEA; "IKEA-style" describes the look only (see `NOTICE`).

```
/flatpack-manual <task description> [--basic | --refined] [--ref <file>]...
```

- The task description may come with attachments: photos of the object, an existing (bad)
  manual, a product page URL. Use them as sources.
- `--refined`: cover approval, zoomed review, fix rounds (the recommended mode).
  `--basic`: one pass, faster and cheaper, some image mistakes may remain.
  No flag: ask in the decision round, with refined as the recommended answer.
- `--ref`: an extra style reference for the illustrations. It is sent to the image backend
  with every request, and that backend may be a cloud service.

Ask questions with the agent's question tool (`AskUserQuestion` in Claude Code). Without one,
write a numbered list of questions with lettered options and wait for the reply. Always put the
recommended option first and mark it "(Recommended)".

## Work folder

Everything goes in `flatpack/<slug>/` next to where the PDF will be written:
`research.md`, `spec.md`, `plan.md`, `manual.json`, `prompts/`, `images/raw/`, `images/`,
`logs/`, `review/`. Keep it after finishing, so the user can ask for changes. The user does not
need to read these files.

Scripts are in this skill's `scripts/` folder; `<skill>` below is the folder that holds this
`SKILL.md`. Run them with Python 3.10+ (`python3`; on some systems `python`)
(`pip install pillow pypdfium2` if needed, or `uv run --with pillow --with pypdfium2 python3 ...`).

## Workflow

Do the seven steps in order. Each ends in a gate: do not start the next step until it holds.

### 1. Analyse the input

Extract the job, the exact products and models, the end result, attachments and flags.
Language: the language of the task description; ask only when unclear; fallback English (US).
Every word in the manual, including on-image labels, uses that language.
Choose a short title in that language; the slug is the title in lowercase ASCII with hyphens
(`Samsung TV Wandmontage` → `samsung-tv-wandmontage`).
**Gate:** you can state the job in one sentence.

### 2. Research

Read `references/research-checklist.md` and `references/hazard-patterns.md`. Research with
the tools you have (web search, fetch, attachments). Write `research.md` with a source per
fact: specs, tools, parts, materials, knowledge, a second person, the order of work, forks,
phase candidates, every risk. Electrical and gas jobs get the four mandatory items from
`hazard-patterns.md`.
**Gate:** every tool, part and material traces to a source or a user answer.

### 3. Decisions

One batched question round, 2 to 4 options per question, recommendation first. Typical:
unclear model, material choice and sizes, build route, phases when unclear, language when
unclear, illustration mode when no flag was given (always ask this one then). Skip the
round when nothing else is open.
**Gate:** no open question changes the page list.

### 4. Specification and plan

Read `references/page-rules.md`. Write `spec.md`: the page list in order, per page its
content, per step the action, draft primary/secondary text, solo or pair, brief name, fork
targets. Write `plan.md`: canonical references first, then batches, then build and review.
Prefer a single phase. Prefer no text on a step.
**Gate:** every step has one brief; every fork target exists.

### 5. Content

1. Read `references/illustration-briefs.md` and `references/manual-json.md`.
2. Write one prompt file per image in `prompts/`.
3. Load the `baoyu-infographic` skill once, only to resolve the image backend and follow its
   rules. Do not run its infographic workflow or its confirmation step. If no backend
   resolves, stop and tell the user which backends would work.
4. Generate canonical references (recurring objects). Attach `assets/style-refs/style-sheet.png`
   (or the `--ref` file) to every image, and `assets/style-refs/character-sheet.png` when
   people appear.
5. Refined: generate the cover, show it, wait for approval; then the rest, 3 in parallel at
   most. Basic: everything in one pass, no approval.
6. Run `python3 <skill>/scripts/prep_images.py images/raw/* --out images` in the work folder.
7. Write `manual.json` with the texts and the prepared images.
**Gate:** one image per brief; `manual.json` lists them all.

### 6. Verify

```bash
python3 <skill>/scripts/build_manual.py flatpack/<slug>/manual.json flatpack/<slug>/draft.pdf
python3 <skill>/scripts/render_pages.py flatpack/<slug>/draft.pdf flatpack/<slug>/review --sheet
```

`build_manual.py` prints the PDF path, or `error: <message>` naming the field or file to fix.
Review the page images against `references/review-checklist.md`: spec match, step logic and
references, language, illustration errors (zoom in, refined mode), text reduction, layout.
Fix and rebuild until the checklist passes. Refined: up to 2 fix rounds per image, then ask
the user. Basic: fix only images that show a step wrongly or unsafely.
**Gate:** the checklist passes on the rendered pages.

### 7. Write the PDF

```bash
python3 <skill>/scripts/build_manual.py flatpack/<slug>/manual.json <slug>.pdf
```

Report: the PDF path, page count, illustration mode, what was fixed (refined), and anything
not verified (a spec the research could not confirm). Mention that the work folder can be used
for later changes.

## Rules that are easy to miss

- No IKEA name, logo or artwork in the manual. "IKEA-style" describes the look only.
- Never draw the hazard cross or the check/cross markers in an image; the page draws them.
- Never patch text inside a generated image; regenerate from a corrected prompt.
- Step numbers restart at 1 in each phase, without a phase prefix. Fork outcomes are `7a`, `7b`.
- Max 2 steps per page; critical, error-prone or very detailed steps go solo.
- Every risk found in research appears in the manual.

## Troubleshooting

- `error: No PDF printer found` → install Google Chrome/Chromium, or `pip install weasyprint`.
- `error: ... image not found: <path>` → the path in `manual.json` is wrong or `prep_images.py`
  did not run.
- The image backend writes no file → retry once; then check `logs/<name>.log` (Codex CLI: run `codex login`).
- An image keeps the same mistake after 2 fixes → describe the fix by body side, hand and
  direction, attach a canonical reference, or ask the user to accept or change the step.
