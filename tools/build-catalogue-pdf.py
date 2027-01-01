#!/usr/bin/env python3
"""Builds the one-document catalogue summary from courses.html. Run from the repo root."""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'assets/courses/Octaspan-training-catalogue.pdf'
READ = """() => Array.from(document.querySelectorAll('article.track')).map(a => {
  const txt = s => a.querySelector(s).textContent.trim();
  const dd = Object.fromEntries(Array.from(a.querySelectorAll('dl div')).map(d => [d.querySelector('dt').textContent, d.querySelector('dd').textContent]));
  return {code: txt('.track-code'), level: txt('.level'), name: txt('.track-title strong'), tag: txt('.track-title span'),
    time: Array.from(a.querySelectorAll('.card-meta .chip')).map(c => c.textContent), aud: txt('.card-aud'),
    glob: dd['Global standards'], reg: dd['Regional regulations']};
})"""
CSS = """<meta charset="utf-8"><style>body{font:10.5px/1.45 Arial,sans-serif;color:#0E1A2B;margin:0}h1{font-size:22px;margin:0 0 4px}
p{margin:0 0 10px}article{break-inside:avoid;border:1px solid #D9E1EC;border-left:4px solid #0083A3;padding:8px 12px;margin:0 0 8px}
h2{font-size:13px;margin:0 0 3px}h2 span{font-weight:400;color:#5B6B85}article p{margin:0 0 3px}</style>"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(java_script_enabled=False)
    page.goto((ROOT / 'courses.html').as_uri())
    page.set_default_timeout(20000)
    tracks = page.evaluate(READ)
    assert len(tracks) == 16, len(tracks)
    e = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
    body = ''.join(
        f"<article><h2>{t['code']} · {e(t['name'])} <span>· {t['level']}</span></h2><p>{e(t['tag'])}</p>"
        f"<p><b>Duration:</b> {e(' · '.join(t['time']))}</p><p><b>For:</b> {e(t['aud'])}</p>"
        f"<p><b>Global standards:</b> {e(t['glob'])}</p><p><b>Regional regulations:</b> {e(t['reg'])}</p></article>" for t in tracks)
    page.set_content(CSS + '<h1>Octaspan Training Catalogue</h1><p>Fifteen role tracks and a board programme. Programme outlines: labs, durations and access terms are confirmed at scoping. '
        'Standards and regulation mappings are curriculum alignment, not legal advice or official accreditation.</p>' + body
        + '<p>www.octaspan.com · Enquiries@Octaspan.com</p>')
    page.pdf(path=str(OUT), format='A4', print_background=True, display_header_footer=True, header_template='<span></span>',
        footer_template='<div style="font-size:8px;width:100%;text-align:center"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
        margin={'top': '14mm', 'bottom': '16mm', 'left': '14mm', 'right': '14mm'})
    browser.close()
print('built', OUT.name)
