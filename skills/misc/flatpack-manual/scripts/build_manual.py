"""Build a flatpack-manual PDF from manual.json.

Usage: python build_manual.py <manual.json> [<out.pdf>]
Default output: <slug>.pdf in the parent of the manual's folder.
"""
from __future__ import annotations

import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from manual_model import ManualError, Page, load_manual, paginate

SKILL_DIR = Path(__file__).resolve().parent.parent
FONTS = SKILL_DIR / "assets" / "fonts"
CSS = SKILL_DIR / "assets" / "templates" / "manual.css"
CHROME_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"]
CHROME_APP_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]
FONT_FACES = [
    ("Noto Sans", "NotoSans-Regular.ttf", 400, None),
    ("Noto Sans", "NotoSans-Bold.ttf", 700, None),
    ("Noto Sans Math", "NotoSansMath-Regular.ttf", 400, "U+2190-21FF, U+2200-22FF"),
]
CROSS_SVG = (
    '<svg class="cross-overlay" viewBox="0 0 100 100" preserveAspectRatio="none">'
    '<path d="M6 6 L94 94 M94 6 L6 94" stroke="#000" stroke-width="10" stroke-linecap="round"'
    ' fill="none" vector-effect="non-scaling-stroke"/></svg>'
)
MARKERS = {
    "ok": '<path d="M28 52 L44 67 L73 35" fill="none" stroke="#000" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>',
    "stop": '<path d="M33 33 L67 67 M67 33 L33 67" fill="none" stroke="#000" stroke-width="8" stroke-linecap="round"/>',
}
e = html.escape


def rich(text: str) -> str:
    """Escape text, then turn **bold** into <b>."""
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(text))


def marker(kind: str) -> str:
    return ('<svg class="marker" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#fff"'
            f' stroke="#000" stroke-width="6"/>{MARKERS[kind]}</svg>')


def _font_css() -> str:
    rules = []
    for family, file, weight, unicode_range in FONT_FACES:
        data = base64.b64encode((FONTS / file).read_bytes()).decode()
        extra = f" unicode-range: {unicode_range};" if unicode_range else ""
        rules.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight};'
                     f' src: url(data:font/ttf;base64,{data}) format("truetype");{extra} }}')
    return "\n".join(rules)


def _img(manual: dict, rel: str, extra: str = "") -> str:
    uri = (Path(manual["_base"]) / rel).resolve().as_uri()
    img = f'<img src="{e(uri)}" alt="">'
    if extra:  # overlays size to the drawing, not to the figure box
        img = f'<span class="frame">{img}{extra}</span>'
    return f'<figure class="fill">{img}</figure>'


def _cover(manual: dict, page: Page) -> str:
    return f'<h1 class="cover-title">{e(manual["title"])}</h1>' + _img(manual, page.items[0]["image"])


def _specs(manual: dict, page: Page) -> str:
    out = []
    if manual.get("specs_title") and page.items[0]["specs"]:
        out.append(f'<h1 class="title">{e(manual["specs_title"])}</h1>')
    for spec in page.items[0]["specs"]:
        rows = "".join(f"<tr><td>{e(str(k))}</td><td>{e(str(v))}</td></tr>" for k, v in spec.get("rows", []))
        out.append(f'<div class="spec"><h2>{e(spec.get("product", ""))}</h2><table>{rows}</table></div>')
    if page.items[0]["specs"]:
        out.append(_phase_overview(manual))
    for alert in page.items[0]["alerts"]:
        label = f'<span class="label">{e(alert["label"])}</span>' if alert.get("label") else ""
        out.append(f'<div class="alert">{label}<p>{rich(alert.get("text", ""))}</p></div>')
    return "".join(out)


def _phase_overview(manual: dict) -> str:
    phases = [p for p in manual["phases"] if p.get("title")]
    if len(phases) < 2:
        return ""
    word = manual.get("step_word", "step")
    lines = []
    for phase in phases:
        numbers = [str(s["n"]) for s in phase["steps"] if str(s["n"]).isdigit()]
        span = f'{numbers[0]}–{numbers[-1]}' if len(numbers) > 1 else "".join(numbers)
        lines.append(f'<b>{e(phase["title"])}</b> · {e(word)} {span}')
    return f'<p class="phases">{"<br>".join(lines)}</p>'



def _names(item: dict) -> str:
    return f'<p class="names">{e(" · ".join(item["names"]))}</p>' if item.get("names") else ""


def _overview(manual: dict, page: Page) -> str:
    item = page.items[0]
    title = f'<h1 class="title">{e(item["title"])}</h1>' if item.get("title") else ""
    groups = "".join(
        f'<div class="group"><h3>{e(g.get("title", ""))}</h3>{_img(manual, g["image"])}{_names(g)}</div>'
        for g in item.get("groups", []))
    groups = f'<div class="groups">{groups}</div>' if groups else ""
    return title + _img(manual, item["image"]) + _names(item) + groups


def _hazards(manual: dict, page: Page) -> str:
    title = manual.get("hazards_title")
    out = [f'<h1 class="title">{e(title)}</h1>'] if title else []
    for hazard in page.items:
        dont = _img(manual, hazard["dont"], CROSS_SVG).replace('class="fill"', 'class="hazard-dont"', 1)
        do = _img(manual, hazard["do"], marker("ok")).replace('class="fill"', 'class="hazard-do"', 1)
        out.append(f'<div class="hazard">{dont}{do}</div>')  # stacked: don't above do
    return "".join(out)


def _phase_cover(manual: dict, page: Page) -> str:
    phase = page.items[0]
    return f'<h1 class="phase-title">{e(phase["title"])}</h1>' + _img(manual, phase["cover"])


def _step(manual: dict, step: dict) -> str:
    primary, secondary = step.get("primary", ""), step.get("secondary", "")
    texts = ""
    if primary:
        texts += f'<p class="primary">{e(primary)}</p>'
    if secondary:
        texts += f'<p class="secondary">{e(secondary)}</p>'
    mid = " mid" if primary and not secondary else ""
    mark = marker(step["outcome"]) if step.get("outcome") else ""
    head = (f'<div class="step-head{mid}"><div class="num">{e(str(step["n"]))}</div>{mark}'
            f'<div class="texts">{texts}</div></div>')
    return f'<article class="step">{head}{_img(manual, step["image"])}</article>'


def _steps(manual: dict, page: Page) -> str:
    return "".join(_step(manual, step) for step in page.items)


RENDERERS = {"cover": _cover, "specs": _specs, "tools": _overview, "materials": _overview,
             "parts": _overview, "hazards": _hazards, "phase_cover": _phase_cover, "steps": _steps}


def render_html(manual: dict, pages: list[Page]) -> str:
    body = []
    for page in pages:
        classes = page.kind
        if page.kind == "steps":
            if len(page.items) == 2:
                classes += " pair"
            else:
                classes += " solo" if page.items[0].get("solo") else " single"
        pnum = f'<div class="pnum {page.side}">{page.number}</div>' if page.number else ""
        body.append(f'<section class="page {classes}">{RENDERERS[page.kind](manual, page)}{pnum}</section>')
    return (f'<!doctype html><html lang="{e(manual["lang"])}"><head><meta charset="utf-8">'
            f'<title>{e(manual["title"])}</title><style>{_font_css()}\n{CSS.read_text(encoding="utf-8")}'
            f'</style></head><body>{"".join(body)}</body></html>')


def _has_weasyprint() -> bool:
    try:
        import weasyprint  # noqa: F401
        return True
    except Exception:  # missing package or missing system libraries
        return False


def find_printer() -> tuple[str, str]:
    for name in CHROME_NAMES:
        found = shutil.which(name)
        if found:
            return "chrome", found
    for path in CHROME_APP_PATHS:
        if Path(path).is_file():
            return "chrome", path
    if _has_weasyprint():
        return "weasyprint", "weasyprint"
    raise ManualError("No PDF printer found: install Google Chrome/Chromium or WeasyPrint (pip install weasyprint)")


def print_pdf(html_path: Path, pdf_path: Path) -> str:
    kind, exe = find_printer()
    if kind == "weasyprint":
        import weasyprint
        weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        return kind
    pdf_path.unlink(missing_ok=True)  # an old draft must not pass as the new build
    with tempfile.TemporaryDirectory() as profile:
        try:
            result = subprocess.run(
            [exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
             f"--user-data-dir={profile}", "--virtual-time-budget=15000",
             f"--print-to-pdf={pdf_path}", html_path.resolve().as_uri()],
            capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired as exc:
            raise ManualError(f"Chrome took longer than 300 s to print {pdf_path}") from exc
    if not pdf_path.is_file() or pdf_path.stat().st_size == 0:
        raise ManualError(f"Chrome did not write {pdf_path}: {result.stderr.strip()[-500:]}")
    return kind


def build(manual_path: Path, out_pdf: Path | None = None) -> Path:
    manual = load_manual(Path(manual_path))
    pages = paginate(manual)
    out_pdf = Path(out_pdf) if out_pdf else Path(manual_path).resolve().parent.parent / f'{manual["slug"]}.pdf'
    html_path = Path(manual["_base"]) / f'{manual["slug"]}.html'
    html_path.write_text(render_html(manual, pages), encoding="utf-8")
    print_pdf(html_path, out_pdf.resolve())
    return out_pdf


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        out = build(Path(argv[1]), Path(argv[2]) if len(argv) == 3 else None)
    except ManualError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
