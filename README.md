# skills

Agent skills I made, grouped by category. They follow the [Agent Skills](https://agentskills.io)
format, so they work in Claude Code, Codex, Cursor and other agents that load skills.

> **Trademarks:** these skills are not affiliated with, endorsed by or connected to any
> company or brand they mention. flatpack-manual is not associated with IKEA in any way;
> "IKEA-style" only describes a drawing style. See each skill's `NOTICE` file.

## Catalog

### Misc

| Skill | What it does |
| --- | --- |
| [flatpack-manual](skills/misc/flatpack-manual/SKILL.md) | Researches a physical job and makes an IKEA-style illustrated instruction manual as a PDF. |

## Install

### Any agent (npx)

```bash
npx skills add TimoWestland/skills --skill flatpack-manual -g
```

Leave out `--skill` to pick from a list, or `-g` to install into the current project only.
`npx skills` does not install dependencies, so also install the ones listed under the skill
below.

### Claude Code plugin

```
/plugin marketplace add TimoWestland/skills
/plugin marketplace add JimLiu/baoyu-skills
/plugin install flatpack-manual@timowestland-skills
```

The plugin installs its dependencies for you, but Claude Code only knows the
`baoyu-skills` marketplace after you add it (second line). Plugin skills are namespaced:
call it as `/flatpack-manual:flatpack-manual`, or just ask for a manual.

Note: Claude Code installs dependencies per plugin, and baoyu-infographic ships inside the
`baoyu-skills` plugin. The dependency therefore installs all 22 baoyu skills, including ones
that can post to X, Weibo and WeChat. flatpack-manual uses only baoyu-infographic and never
posts anything. To get only the skills you need, use the npx install above for both
flatpack-manual and baoyu-infographic instead of the plugin.

## Skills

### flatpack-manual

```
/flatpack-manual Mount my Samsung 55" TV on the wall with a D-Line DTBF400 bracket
```

The skill researches the job, asks you only about real decisions, plans the pages, generates
the illustrations, checks them for the usual AI mistakes, and writes `<job-name>.pdf`: a cover,
specifications, alerts, tools, do and don't hazard pages, materials, parts, and numbered
steps with forks (`7a` / `7b`) and phases for long jobs. Electrical and gas jobs always get a
licensed-installer alert and isolate-and-verify steps.

```
/flatpack-manual <what you want to do> [--basic | --refined] [--ref <style-reference>]
```

- `--refined` (recommended; asked when you give no flag): you approve the cover first, every
  illustration is checked up close and fixed when wrong. Slower, more image generations.
- `--basic`: one pass, faster and cheaper; some illustration mistakes may remain.
- `--ref`: your own style reference image or PDF page. It is sent to the image backend with
  every request, and that backend may be a cloud service, so do not use confidential images.

Attach photos, the existing manual or a product link to give the research better sources. The
work is kept in `flatpack/<job-name>/`, so you can ask for changes later.

**Requirements**

- Python 3.10+ with `pillow` and `pypdfium2`.
- Google Chrome or Chromium to print the PDF (or `pip install weasyprint`).
- The [baoyu-infographic](https://github.com/JimLiu/baoyu-skills) skill
  (`npx skills add JimLiu/baoyu-skills --skill baoyu-infographic -g`), plus an image backend it
  can resolve: the Codex CLI (`codex login`), a native image tool in your agent, or
  `baoyu-image-gen`. flatpack-manual uses it only to pick the backend and follow its rules.
- Claude.ai on the web is not supported (no image backend and no PDF printer there).

Tests: `uv run --with pytest --with pillow --with pypdfium2 pytest skills/misc/flatpack-manual/scripts`

Not affiliated with, endorsed by or connected to IKEA. "IKEA-style" only describes the
wordless, line-drawing look of flat-pack manuals. The manuals are AI-generated: check
measurements, loads and safety steps against the product documentation, and hire a
professional for work you are not sure about.

## Adding a skill

1. Put it in `skills/<category>/<skill-name>/SKILL.md` (lowercase, hyphens).
2. Add a plugin entry to `.claude-plugin/marketplace.json` with
   `"source": "./skills/<category>/<skill-name>"`, `"strict": false` and `"skills": ["./"]`.
3. Add a row to the catalog above and run `claude plugin validate .`.

## License

MIT. Bundled fonts in flatpack-manual are under the SIL Open Font License
(`skills/misc/flatpack-manual/assets/fonts/OFL.txt`).
