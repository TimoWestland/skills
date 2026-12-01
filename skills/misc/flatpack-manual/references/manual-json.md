# manual.json

Read when writing or editing `flatpack/<slug>/manual.json`. `build_manual.py` validates it and
stops with a message that names the field or file.

## Fields

| Field | Type | Required | Notes |
|---|---|---|---|
| `title` | string | yes | Shown in caps on the cover. |
| `lang` | string | yes | BCP 47 code (`nl`, `en-US`, `de`). |
| `slug` | string | no | Default: derived from `title`. Lowercase ASCII words joined by `-`. Also the PDF name. |
| `step_word` | string | no | Word for "step" in the phase overview, in the manual language (`stap`, `Schritt`). Default `step`. |
| `cover.image` | path | yes | End-result illustration. |
| `specs_title` | string | no | Heading of the specs page. |
| `specs[]` | `{product, rows: [[label, value]]}` | no | One table per product. |
| `alerts[]` | `{label?, text}` | no | `label` is the black badge ("NOTE", "LET OP"). `text` may use `**bold**`. |
| `tools` | `{title, image, names[], groups[]?}` | yes in practice | `groups[]`: `{title, image, names[]}` for items needed only in some cases. |
| `hazards[]` | `{dont, do}` | no | Two image paths. Never draw the cross or check in the images. |
| `materials` | `{title?, image}` | no | |
| `parts` | `{image}` | no | |
| `hazards_title` | string | no | Heading on hazard pages. Usually left out. |
| `phases[]` | see below | yes | At least one. |

Phase: `{title, cover?, steps[]}`. `title` empty = no phase cover. `cover` is required when
`title` is set.

Step: `{n, image, primary?, secondary?, solo?, outcome?, goto?}`.
- `n`: string, unique in its phase (`"1"`, `"7a"`).
- `outcome`: `"ok"` or `"stop"` (fork outcomes only).
- `goto`: the `n` of a step in the same phase.

All image paths are relative to the folder of `manual.json`. Use the prepared JPEGs from
`prep_images.py` (`images/`), not the raw PNGs.

## Example (single phase with a fork)

```json
{
  "title": "Replace bike chain", "lang": "en-US", "step_word": "step",
  "cover": {"image": "images/00-cover.jpg"},
  "specs_title": "Shimano CN-HG601 11-speed",
  "specs": [{"product": "Chain", "rows": [["Links (new)", "116"], ["Pin", "Quick-Link SM-CN910"]]}],
  "alerts": [{"label": "NOTE", "text": "Count the links of the old chain **before** you remove it."}],
  "tools": {"title": "Tools", "image": "images/01-tools.jpg",
            "names": ["Chain tool", "Quick-link pliers", "Chain checker", "Rag"]},
  "hazards": [{"dont": "images/02-dont-fingers.jpg", "do": "images/02-do-fingers.jpg"}],
  "parts": {"image": "images/03-parts.jpg"},
  "phases": [{"title": "", "steps": [
    {"n": "1", "image": "images/s01.jpg"},
    {"n": "2", "image": "images/s02.jpg", "primary": "Measure the chain with the checker.", "solo": true},
    {"n": "2a", "image": "images/s02a.jpg", "primary": "0.5 or less → stop, the chain is still good.", "outcome": "stop"},
    {"n": "2b", "image": "images/s02b.jpg", "primary": "0.75 or more → continue with step 3.", "outcome": "ok", "goto": "3"},
    {"n": "3", "image": "images/s03.jpg"}
  ]}]
}
```
