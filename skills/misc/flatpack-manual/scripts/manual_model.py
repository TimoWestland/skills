"""Load, validate and paginate a flatpack-manual `manual.json`.

Schema and rules: references/manual-json.md. Page rules: references/page-rules.md.
"""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
OUTCOMES = {"ok", "stop"}
SPEC_PAGE_BUDGET = 24  # table rows a specs page holds
ALERT_ROWS = 3  # rows one alert takes on a specs page
HAZARDS_PER_PAGE = 1  # don't above do, one pair per page


class ManualError(Exception):
    """A manual.json problem, with a message that names the field or file."""


@dataclass
class Page:
    kind: str  # cover, specs, tools, hazards, materials, parts, phase_cover, steps
    number: int | None = None
    side: str | None = None  # "left" | "right" | None
    items: list[dict] = field(default_factory=list)


# letters NFKD does not split into a base letter plus accent
TRANSLITERATE = str.maketrans({"ß": "ss", "ø": "o", "Ø": "O", "æ": "ae", "Æ": "AE", "œ": "oe",
                               "Œ": "OE", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "þ": "th", "ð": "d"})


def slugify(title: str) -> str:
    """ASCII slug; 'manual' when nothing Latin is left (set `slug` in manual.json instead)."""
    text = unicodedata.normalize("NFKD", title.translate(TRANSLITERATE))
    ascii_text = text.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-") or "manual"


def _require(cond: bool, message: str) -> None:
    if not cond:
        raise ManualError(message)


def _check_image(base: Path, rel: object, where: str) -> None:
    _require(isinstance(rel, str) and rel != "", f"{where}: image path is missing")
    _require((base / rel).is_file(), f"{where}: image not found: {rel}")


def _image_fields(manual: dict) -> list[tuple[str, object]]:
    found = [("cover.image", manual["cover"].get("image"))]
    for key in ("tools", "materials", "parts"):
        if manual.get(key):
            found.append((f"{key}.image", manual[key].get("image")))
    for i, group in enumerate((manual.get("tools") or {}).get("groups", [])):
        found.append((f"tools.groups[{i}].image", group.get("image")))
    for i, hazard in enumerate(manual.get("hazards", [])):
        found += [(f"hazards[{i}].do", hazard.get("do")), (f"hazards[{i}].dont", hazard.get("dont"))]
    for p, phase in enumerate(manual["phases"]):
        if phase.get("title"):
            found.append((f"phases[{p}].cover", phase.get("cover")))
        for step in phase.get("steps", []):
            found.append((f"phases[{p}] step {step.get('n')}", step.get("image")))
    return found


def _check_phases(manual: dict) -> None:
    phases = manual.get("phases")
    _require(isinstance(phases, list) and phases, "phases: at least one phase is required")
    for p, phase in enumerate(phases):
        steps = phase.get("steps")
        _require(isinstance(steps, list) and steps, f"phases[{p}]: at least one step is required")
        numbers = [str(s.get("n", "")) for s in steps]
        _require(all(numbers), f"phases[{p}]: every step needs 'n'")
        dupes = {n for n in numbers if numbers.count(n) > 1}
        _require(not dupes, f"phases[{p}]: duplicate step numbers {sorted(dupes)}")
        for step in steps:
            where = f"phases[{p}] step {step['n']}"
            if "goto" in step:
                _require(str(step["goto"]) in numbers, f"{where}: goto {step['goto']} is not a step in this phase")
            if "outcome" in step:
                _require(step["outcome"] in OUTCOMES, f"{where}: outcome must be one of {sorted(OUTCOMES)}")
            _require(isinstance(step.get("solo", False), bool), f"{where}: solo must be true or false")


def load_manual(path: Path) -> dict:
    path = Path(path)
    try:
        manual = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ManualError(f"{path}: cannot read manual.json ({exc})") from exc
    for key in ("title", "lang"):
        _require(isinstance(manual.get(key), str) and manual[key].strip(), f"{key} is required")
    _require(isinstance(manual.get("cover"), dict), "cover.image is required")
    manual.setdefault("slug", slugify(manual["title"]))
    _require(bool(SLUG_RE.match(manual["slug"])), f"slug '{manual['slug']}' must be lowercase-hyphenated ASCII")
    _check_phases(manual)
    base = path.parent
    for where, rel in _image_fields(manual):
        _check_image(base, rel, where)
    manual["_base"] = str(base.resolve())
    return manual


def _pair_steps(steps: list[dict]) -> list[list[dict]]:
    groups: list[list[dict]] = []
    pending: list[dict] = []
    for step in steps:
        if step.get("solo"):
            if pending:
                groups.append(pending)
                pending = []
            groups.append([step])
            continue
        pending.append(step)
        if len(pending) == 2:
            groups.append(pending)
            pending = []
    if pending:
        groups.append(pending)
    return groups


def _spec_units(manual: dict) -> list[tuple[int, str, dict]]:
    """(rows used, kind, item) in page order: spec tables cut to fit a page, then alerts."""
    units = []
    for spec in manual.get("specs", []):
        rows = spec.get("rows", [])
        for i in range(0, max(len(rows), 1), SPEC_PAGE_BUDGET):
            chunk = rows[i:i + SPEC_PAGE_BUDGET]
            units.append((max(len(chunk), 1), "specs", {**spec, "rows": chunk}))
    units += [(ALERT_ROWS, "alerts", alert) for alert in manual.get("alerts", [])]
    return units


def _spec_pages(manual: dict) -> list[Page]:
    titled = [p for p in manual["phases"] if p.get("title")]
    overview = len(titled) if len(titled) > 1 else 0  # phase overview lines on the first page
    pages: list[dict] = []
    used = SPEC_PAGE_BUDGET
    for cost, kind, item in _spec_units(manual):
        if used + cost > SPEC_PAGE_BUDGET:
            pages.append({"specs": [], "alerts": [], "first": not pages})
            used = overview if len(pages) == 1 else 0
        pages[-1][kind].append(item)
        used += cost
    return [Page("specs", items=[page]) for page in pages]


def paginate(manual: dict) -> list[Page]:
    pages = [Page("cover", items=[manual["cover"]])]
    pages += _spec_pages(manual)
    if manual.get("tools"):
        pages.append(Page("tools", items=[manual["tools"]]))
    hazards = manual.get("hazards", [])
    for i in range(0, len(hazards), HAZARDS_PER_PAGE):
        pages.append(Page("hazards", items=hazards[i:i + HAZARDS_PER_PAGE]))
    for key in ("materials", "parts"):
        if manual.get(key):
            pages.append(Page(key, items=[manual[key]]))
    for phase in manual["phases"]:
        if phase.get("title"):
            pages.append(Page("phase_cover", items=[phase]))
        pages += [Page("steps", items=group) for group in _pair_steps(phase["steps"])]
    for index, page in enumerate(pages, start=1):
        if page.kind not in ("cover", "phase_cover"):
            page.number = index
            page.side = "right" if index % 2 else "left"
    return pages
