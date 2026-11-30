"""Exporter le poster SVG en PDF vectoriel au format A1."""

from pathlib import Path

from playwright.sync_api import sync_playwright

reports = Path(__file__).resolve().parents[1] / "reports"
drawing = (reports / "poster-a1.svg").read_text(encoding="utf-8")
html = f"""<!doctype html><html lang="fr"><meta charset="utf-8">
<style>
@page {{ size: 594mm 841mm; margin: 0; }}
html, body {{ margin: 0; padding: 0; }}
svg {{ width: 594mm; height: 841mm; display: block; }}
</style>
<body>{drawing}</body></html>"""

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page()
    page.set_content(html)
    page.evaluate("document.fonts.ready")
    page.pdf(path=reports / "poster-a1.pdf", print_background=True, prefer_css_page_size=True)
    browser.close()
