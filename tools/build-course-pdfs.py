#!/usr/bin/env python3
"""Rebuild the course detail PDFs in assets/courses/ from the programmes on courses.html.
Run from the repository root after editing any programme:  python3 tools/build-course-pdfs.py"""
import base64, pathlib, sys
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).resolve().parent.parent
logo = 'data:image/png;base64,' + base64.b64encode((root / 'assets/logo.png').read_bytes()).decode()
CSS = '''
@page{size:A4;margin:14mm 14mm 18mm;}
body{font-family:'IBM Plex Sans',Arial,Helvetica,sans-serif;color:#101826;font-size:10.5pt;line-height:1.45;margin:0;}
header{background:#0E1A2B;padding:10px 16px;display:flex;justify-content:space-between;align-items:center;color:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact;}
header img{height:40px;}
.code{font-family:'IBM Plex Mono',monospace;color:#0083A3;font-size:10pt;margin-top:18px;}
h1{font-family:'Source Serif 4',Georgia,serif;font-size:20pt;line-height:1.2;margin:4px 0 6px;color:#0E1A2B;}
h2{font-family:'Source Serif 4',Georgia,serif;font-size:12.5pt;margin:18px 0 8px;color:#0E1A2B;break-after:avoid;}
.tagline{color:#5B6B85;margin:0;}
dl{margin:0;} dt{font-size:8pt;text-transform:uppercase;letter-spacing:.05em;color:#5B6B85;margin-top:10px;break-after:avoid;} dd{margin:2px 0 0;}
table{width:100%;border-collapse:collapse;font-size:9.5pt;} th,td{border:1px solid #D9E1EC;padding:6px 8px;text-align:left;vertical-align:top;}
th{background:#ECF1F7;-webkit-print-color-adjust:exact;print-color-adjust:exact;} tr{break-inside:avoid;}
.note{margin-top:18px;padding-top:10px;border-top:2px solid #0083A3;font-size:8.5pt;color:#5B6B85;break-inside:avoid;}
'''
CSS += (':root{--ink:#0E1A2B;--navy:#132A46;--cyan-dark:#0083A3;--paper:#F6F8FB;--paper-alt:#ECF1F7;--line:#D9E1EC;--steel:#5B6B85;'
        "--amber:#D9902E;--radius:3px;--font-serif:'Source Serif 4',Georgia,serif;}" + (root / 'assets/diagrams.css').read_text(encoding='utf-8')
        + '.dg{break-inside:avoid;margin-top:16px;} .dg-flow{grid-template-columns:repeat(3,minmax(0,1fr));} .dg-flow li+li::before{content:none;} .dg-heat th,.dg-heat td{border:0;font-size:8pt;padding:3px 6px;}')
NOTE = ('Programme outline. Labs, durations and access terms are confirmed at scoping. Standards and regulation mappings are '
        'indicative, not legal advice, and do not imply accreditation or endorsement by any standards body or regulator.<br>'
        '<strong>Octaspan Cybersecurity Solutions</strong> · www.octaspan.com · Enquiries@Octaspan.com')

with sync_playwright() as p:
    browser = p.chromium.launch()
    src = browser.new_page(java_script_enabled=False)
    src.route('http**/*', lambda r: r.abort())
    src.goto((root / 'courses.html').as_uri())
    tracks = src.eval_on_selector_all('article.track', '''els => els.map(t => ({
        id: t.id,
        code: t.querySelector('.track-code').textContent,
        name: t.querySelector('.track-title strong').innerHTML,
        tagline: t.querySelector('.track-title span').innerHTML,
        facts: t.querySelector('.track-facts').innerHTML,
        diagram: t.querySelector('figure.dg')?.outerHTML || '',
        note: t.querySelector('.syl-note')?.outerHTML || '',
        tables: [...t.querySelectorAll('.track-body > .table-scroll')].map(x => x.innerHTML),
        strip: t.querySelector('.track-strip').innerHTML }))''')
    out = browser.new_page()
    if sys.argv[1:]:  # optional course codes: rebuild only those
        tracks = [t for t in tracks if t['code'] in sys.argv[1:]]
    for t in tracks:
        out.set_content(f'''<!doctype html><meta charset="utf-8"><title>{t['code']} {t['name']}</title><style>{CSS}</style>
<header><img src="{logo}" alt="Octaspan"><span>Course details</span></header>
<div class="code">{t['code']}</div><h1>{t['name']}</h1><p class="tagline">{t['tagline']}</p>
<dl>{t['facts']}</dl>{t['diagram']}<h2>Syllabus</h2>{t['note'] or t['tables'][0]}<h2>Delivery options</h2>{t['tables'][-1]}
<h2>Standards and regulations</h2><dl>{t['strip']}</dl><p class="note">{NOTE}</p>''', wait_until='load')
        out.pdf(path=str(root / f"assets/courses/{t['code']}.pdf"), prefer_css_page_size=True, print_background=True)
    browser.close()
    print(len(tracks), 'PDFs written to assets/courses/')
