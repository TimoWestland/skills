# Research checklist

Read at workflow step 2. Write the findings to `flatpack/<slug>/research.md`, one line per
fact with its source (URL, attached document page, or "user"). A fact without a source is a
guess: mark it `(assumed)` and confirm it in the decision round or leave it out.

## Every job

- The end result in one sentence, and how the user will know it is done.
- Exact products and models named, with the specs a reader needs (weight, size, load limit,
  standard such as VESA, power rating). Specs go on the specs page.
- Tools: what each step needs. Include consumables (tape, glue, grease) and helpers
  (blanket, bucket, rag). Include a second person when something is heavy (over ~20 kg),
  large, or needs holding while fixing.
- Parts: parts in the box, parts to buy, replacement parts with their part numbers.
  Note box parts that must **not** be used (wrong plugs for this wall).
- Materials (build from scratch): type, thickness, size and count per piece; a cut list.
- Knowledge: settings, torque values, measurements, curing or drying times.
- Order of work and dependencies: which steps produce something later steps need.
- Forks: tests whose result changes the route (wall type, wear gauge), and route choices.
- Risks: go through `hazard-patterns.md` and note each that applies.
- Time needed and difficulty, for the specs page when useful.

## Per job type

| Job type | Also collect |
|---|---|
| Install / mount | Surface type (solid, hollow, plasterboard), fixings per surface, hidden pipes and cables, distances and heights, load rating of fixings. |
| Assemble (kit, furniture, bad manual) | The real part list from the box or manual, hardware counts, orientation marks, wall anchoring for tall furniture. |
| Build from materials | Cut list, joint type, screws/glue, finishing, which material sizes are sold as standard. |
| Repair / replace part | Model and serial range, correct part number, how to open the casing, connectors and cables that break easily, screws of different lengths and where they go. |
| Maintenance | Interval, product to use (descaler, grease type), what not to use. |
| Car basics | Exact model and year, part number, jack points, wheel nut torque, parking brake and wheel chocks. |
| Disassembly | Reverse order, how to label and bag parts, which parts are under tension. |
| Electrical | Isolation point (breaker), verify-dead method, wire colours for the country, legal limits for DIY work in the country. |
| Gas | Shut-off valve, leak check method, legal limits (in most countries gas work needs a licensed installer). |

## Sources

Prefer the manufacturer manual and spec sheet, then the retailer page, then established repair
guides. Attachments from the user beat web sources for the exact item they own. Never invent a
part number, a torque value or a dimension: ask or leave it out.
