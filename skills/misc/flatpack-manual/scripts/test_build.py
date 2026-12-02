"""Self-check for the flatpack-manual scripts. Run: pytest scripts/test_build.py"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from manual_model import ManualError, load_manual, paginate, slugify  # noqa: E402

def _white_png() -> bytes:
    import io
    from PIL import Image as PILImage

    buf = io.BytesIO()
    PILImage.new("RGB", (1, 1), "white").save(buf, "PNG")
    return buf.getvalue()


PNG = _white_png()  # 1x1 white PNG


def make_manual(tmp_path: Path, **overrides) -> Path:
    """Write a manual.json plus the images it names; return its path."""
    data = {
        "title": "TV wandmontage",
        "lang": "nl",
        "cover": {"image": "images/cover.png"},
        "phases": [{"title": "", "steps": [{"n": "1", "image": "images/s.png"}]}],
    }
    data.update(overrides)
    (tmp_path / "images").mkdir(exist_ok=True)
    for name in ("cover.png", "s.png", "x.png"):
        (tmp_path / "images" / name).write_bytes(PNG)
    path = tmp_path / "manual.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def steps(*specs):
    """steps("1", "2s", "3") -> step dicts; a trailing 's' marks a solo step."""
    out = []
    for s in specs:
        solo = s.endswith("s")
        out.append({"n": s.rstrip("s"), "image": "images/s.png", "solo": solo})
    return out


def step_groups(pages):
    return [[i["n"] for i in p.items] for p in pages if p.kind == "steps"]


def test_slugify():
    assert slugify("TV wandmontage") == "tv-wandmontage"
    assert slugify("Wandmontage für Küche") == "wandmontage-fur-kuche"
    assert slugify("Réparer le vélo !") == "reparer-le-velo"


def test_missing_image_names_path(tmp_path):
    path = make_manual(tmp_path, cover={"image": "images/nope.jpg"})
    with pytest.raises(ManualError, match="images/nope.jpg"):
        load_manual(path)


def test_goto_must_exist(tmp_path):
    bad = [{"n": "1", "image": "images/s.png", "goto": "99", "outcome": "ok"}]
    path = make_manual(tmp_path, phases=[{"title": "", "steps": bad}])
    with pytest.raises(ManualError, match="99"):
        load_manual(path)


def test_slug_derived_from_title(tmp_path):
    assert load_manual(make_manual(tmp_path))["slug"] == "tv-wandmontage"


def test_footer_parity(tmp_path):
    manual = load_manual(make_manual(tmp_path, phases=[{"title": "", "steps": steps("1", "2", "3s", "4")}]))
    pages = paginate(manual)
    assert pages[0].kind == "cover" and pages[0].number is None
    numbered = [p for p in pages if p.number is not None]
    assert numbered
    for p in numbered:
        assert p.side == ("right" if p.number % 2 else "left")


def test_step_pairing(tmp_path):
    def groups(*specs):
        m = load_manual(make_manual(tmp_path, phases=[{"title": "", "steps": steps(*specs)}]))
        return step_groups(paginate(m))

    assert groups("1", "2", "3s", "4", "5") == [["1", "2"], ["3"], ["4", "5"]]
    assert groups("1", "2s", "3") == [["1"], ["2"], ["3"]]
    assert groups("1") == [["1"]]
    assert groups("1s", "2", "3", "4") == [["1"], ["2", "3"], ["4"]]


def test_phase_restart_and_cover(tmp_path):
    phases = [
        {"title": "Mal maken", "cover": "images/x.png", "steps": steps("1", "2", "3")},
        {"title": "Ophangen", "cover": "images/x.png", "steps": steps("1", "2")},
    ]
    pages = paginate(load_manual(make_manual(tmp_path, phases=phases)))
    kinds = [p.kind for p in pages]
    assert kinds == ["cover", "phase_cover", "steps", "steps", "phase_cover", "steps"]
    assert all(p.number is None for p in pages if p.kind == "phase_cover")
    assert step_groups(pages) == [["1", "2"], ["3"], ["1", "2"]]


def test_specs_alerts_share_page(tmp_path):
    def spec_pages(rows):
        specs = [{"product": "TV", "rows": [["a", "b"]] * rows}]
        alerts = [{"label": "LET OP", "text": "Zachte muur."}]
        pages = paginate(load_manual(make_manual(tmp_path, specs=specs, alerts=alerts)))
        return [p for p in pages if p.kind == "specs"]

    assert len(spec_pages(2)) == 1
    assert len(spec_pages(30)) == 2


def test_page_order(tmp_path):
    pages = paginate(load_manual(make_manual(
        tmp_path,
        specs=[{"product": "TV", "rows": [["a", "b"]]}],
        tools={"title": "Benodigdheden", "image": "images/x.png", "names": ["Boor"]},
        hazards=[{"do": "images/x.png", "dont": "images/x.png"}] * 3,
        materials={"image": "images/x.png"},
        parts={"image": "images/x.png"},
    )))
    assert [p.kind for p in pages] == [
        "cover", "specs", "tools", "hazards", "hazards", "hazards", "materials", "parts", "steps"]


# --- Task 4: HTML render and PDF print ---------------------------------------
import build_manual  # noqa: E402


def build_html(tmp_path, **overrides):
    manual = load_manual(make_manual(tmp_path, **overrides))
    return build_manual.render_html(manual, paginate(manual))


def test_html_escapes_text(tmp_path):
    step = {"n": "1", "image": "images/s.png", "primary": "Ø 6 & 8 <mm> → ≈"}
    html = build_html(tmp_path, phases=[{"title": "", "steps": [step]}])
    assert "Ø 6 &amp; 8 &lt;mm&gt; → ≈" in html


def test_html_declares_math_font(tmp_path):
    html = build_html(tmp_path)
    assert "Noto Sans Math" in html and "unicode-range" in html


def test_dont_has_overlay_cross(tmp_path):
    html = build_html(tmp_path, hazards=[{"do": "images/x.png", "dont": "images/x.png"}])
    dont = html.split('class="hazard-dont"')[1].split("</figure>")[0]
    do = html.split('class="hazard-do"')[1].split("</figure>")[0]
    assert 'class="cross-overlay"' in dont
    assert 'class="cross-overlay"' not in do


def test_cover_has_no_page_number(tmp_path):
    html = build_html(tmp_path)
    cover = html.split('<section class="page cover')[1].split("</section>")[0]
    assert 'class="pnum' not in cover


def test_no_printer_error(monkeypatch):
    monkeypatch.setattr(build_manual.shutil, "which", lambda name: None)
    monkeypatch.setattr(build_manual, "CHROME_APP_PATHS", [])
    monkeypatch.setattr(build_manual, "_has_weasyprint", lambda: False)
    with pytest.raises(ManualError) as err:
        build_manual.find_printer()
    assert "Chrome" in str(err.value) and "WeasyPrint" in str(err.value)


def _printer_available():
    try:
        build_manual.find_printer()
        return True
    except ManualError:
        return False


@pytest.mark.skipif(not _printer_available(), reason="no PDF printer installed")
def test_builds_pdf_with_page_count(tmp_path):
    import pypdfium2

    path = make_manual(tmp_path, phases=[{"title": "", "steps": steps("1", "2", "3s")}])
    out = tmp_path / "out.pdf"
    build_manual.build(path, out)
    pdf = pypdfium2.PdfDocument(str(out))
    assert len(pdf) == len(paginate(load_manual(path)))
    images = [o for o in pdf[0].get_objects() if o.type == pypdfium2.raw.FPDF_PAGEOBJ_IMAGE]
    assert images, "cover image was not embedded"


# --- Task 5: image prep and page render --------------------------------------
from PIL import Image  # noqa: E402

import prep_images  # noqa: E402
import render_pages  # noqa: E402


def test_prep_whitens_and_crops(tmp_path):
    src = tmp_path / "in.png"
    img = Image.new("RGB", (400, 300), (250, 249, 247))
    img.paste((0, 0, 0), (150, 120, 250, 170))
    img.save(src)
    out = Image.open(prep_images.prep(src, tmp_path / "out.jpg"))
    assert out.size == (100 + 48, 50 + 48)
    assert min(out.getpixel((0, 0))) >= 250


def test_prep_all_white_image(tmp_path):
    src = tmp_path / "white.png"
    Image.new("RGB", (64, 48), (255, 255, 255)).save(src)
    assert Image.open(prep_images.prep(src, tmp_path / "w.jpg")).size == (64, 48)


@pytest.mark.skipif(not _printer_available(), reason="no PDF printer installed")
def test_render_page_count(tmp_path):
    path = make_manual(tmp_path, phases=[{"title": "", "steps": steps("1", "2", "3s")}])
    pdf = build_manual.build(path, tmp_path / "out.pdf")
    pngs = render_pages.render(pdf, tmp_path / "pages")
    assert len(pngs) == len(paginate(load_manual(path)))
    sheet = render_pages.contact_sheet(pngs, tmp_path / "sheet.jpg")
    assert sheet.is_file()


# --- Task 9 findings: v2 parity ----------------------------------------------
def test_alert_bold_markup(tmp_path):
    alerts = [{"label": "LET OP", "text": "Boor **proefgaten zonder klop** <stap 7>."}]
    html = build_html(tmp_path, alerts=alerts)
    assert "Boor <b>proefgaten zonder klop</b> &lt;stap 7&gt;." in html


def test_tool_groups_render(tmp_path):
    tools = {"title": "Benodigdheden", "image": "images/x.png", "names": ["Boor"],
             "groups": [{"title": "Voor de mal", "image": "images/x.png", "names": ["Breekmes"]}]}
    html = build_html(tmp_path, tools=tools)
    assert "Voor de mal" in html and "Breekmes" in html


def test_phase_overview_on_specs_page(tmp_path):
    phases = [{"title": "Mal maken", "cover": "images/x.png", "steps": steps("1", "2")},
              {"title": "Ophangen", "cover": "images/x.png", "steps": steps("1")}]
    html = build_html(tmp_path, phases=phases, specs=[{"product": "TV", "rows": [["a", "b"]]}])
    specs = html.split('<section class="page specs')[1].split("</section>")[0]
    assert "Mal maken" in specs and "1–2" in specs


# --- Final review fixes ------------------------------------------------------
def test_slugify_letters_without_decomposition():
    assert slugify("Straße") == "strasse"
    assert slugify("Søfa på væggen") == "sofa-pa-vaeggen"
    assert slugify("Монтаж телевизора") == "manual"


def test_stale_pdf_is_not_success(tmp_path, monkeypatch):
    html_path, pdf = tmp_path / "m.html", tmp_path / "m.pdf"
    html_path.write_text("<html></html>")
    pdf.write_bytes(b"%PDF old draft")
    monkeypatch.setattr(build_manual, "find_printer", lambda: ("chrome", "chrome"))

    class Result:
        returncode, stderr = 1, "crash"

    monkeypatch.setattr(build_manual.subprocess, "run", lambda *a, **k: Result())
    with pytest.raises(ManualError, match="did not write"):
        build_manual.print_pdf(html_path, pdf)


def test_prep_whitens_cream_paper(tmp_path):
    src = tmp_path / "cream.png"
    img = Image.new("RGB", (400, 300), (248, 244, 232))
    img.paste((0, 0, 0), (150, 120, 250, 170))
    img.save(src)
    out = Image.open(prep_images.prep(src, tmp_path / "c.jpg"))
    assert out.size == (148, 98)
    assert min(out.getpixel((0, 0))) >= 250


def test_lone_step_page_is_marked_single(tmp_path):
    html = build_html(tmp_path, phases=[{"title": "", "steps": steps("1", "2s")}])
    assert 'class="page steps single"' in html


# --- PR review fixes ---------------------------------------------------------
def test_fixture_png_is_valid():
    import io
    from PIL import Image as PILImage

    PILImage.open(io.BytesIO(PNG)).load()  # raises on a corrupt PNG


def _spec_pages(tmp_path, rows=0, n_alerts=0):
    specs = [{"product": "TV", "rows": [[f"k{i}", "v"] for i in range(rows)]}] if rows else []
    alerts = [{"label": "LET OP", "text": f"alert {i}"} for i in range(n_alerts)]
    pages = paginate(load_manual(make_manual(tmp_path, specs=specs, alerts=alerts)))
    return [p for p in pages if p.kind == "specs"]


def test_long_specs_split_across_pages(tmp_path):
    pages = _spec_pages(tmp_path, rows=60)
    assert len(pages) == 3
    rows = [r[0] for p in pages for s in p.items[0]["specs"] for r in s["rows"]]
    assert rows == [f"k{i}" for i in range(60)]


def test_many_alerts_split_across_pages(tmp_path):
    pages = _spec_pages(tmp_path, n_alerts=10)  # 10 x 3 rows > 24
    assert len(pages) == 2
    texts = [a["text"] for p in pages for a in p.items[0]["alerts"]]
    assert texts == [f"alert {i}" for i in range(10)]


def test_phase_overview_on_alerts_only_page(tmp_path):
    phases = [{"title": "Mal maken", "cover": "images/x.png", "steps": steps("1", "2")},
              {"title": "Ophangen", "cover": "images/x.png", "steps": steps("1")}]
    html = build_html(tmp_path, phases=phases, alerts=[{"label": "LET OP", "text": "Zachte muur."}])
    specs = html.split('<section class="page specs')[1].split("</section>")[0]
    assert "Mal maken" in specs
