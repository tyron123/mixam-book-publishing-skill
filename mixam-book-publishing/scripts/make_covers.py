#!/usr/bin/env python3
"""Generate front cover, back cover and spine PDFs for a Mixam hardcover (separate-file route).

Covers get a 20 mm bleed on every side; the spine is exact trim size. TrimBox is set so the
trim is explicit. Requires: pip install playwright pypdf ; playwright install chromium
Example:
  python3 make_covers.py --title "My Cookbook" --subtitle "Family recipes" --author "Jane" \
      --spine-mm 21 --image collage.png --blurb "A short back-cover text." --out ./covers
"""
import argparse, base64, io, os
from html import escape
from PIL import Image
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

ap = argparse.ArgumentParser()
ap.add_argument('--title', required=True); ap.add_argument('--subtitle', default=''); ap.add_argument('--author', default='')
ap.add_argument('--blurb', default=''); ap.add_argument('--image', help='picture for the back cover (framed, not full-bleed)')
ap.add_argument('--spine-mm', type=float, required=True, help='read it from the Mixam price calculator for your final page count')
ap.add_argument('--trim', default='210x297', help='trim size in mm, WxH'); ap.add_argument('--bleed', type=float, default=20)
ap.add_argument('--bg', default='#1F3B34'); ap.add_argument('--accent', default='#EBA91C'); ap.add_argument('--text', default='#F6EBD3')
ap.add_argument('--font', default='Georgia, serif'); ap.add_argument('--out', default='.')
a = ap.parse_args()
TW, TH = [float(x) for x in a.trim.lower().split('x')]; BL = a.bleed; W, H = TW + 2*BL, TH + 2*BL
os.makedirs(a.out, exist_ok=True)

def b64(path):
    im = Image.open(path).convert('RGB'); buf = io.BytesIO(); im.save(buf, 'PNG')
    return base64.b64encode(buf.getvalue()).decode(), im.size

CSS = f'''@page{{size:{W}mm {H}mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{background:{a.bg};-webkit-print-color-adjust:exact;print-color-adjust:exact;font-family:{a.font};color:{a.text}}}
.pg{{position:relative;width:{W}mm;height:{H}mm;background:{a.bg};overflow:hidden}}
.tr{{position:absolute;left:{BL}mm;top:{BL}mm;width:{TW}mm;height:{TH}mm}}
.f{{position:absolute;inset:12mm;border:.6pt solid {a.accent}}}
.c{{text-align:center;position:absolute;left:15mm;right:15mm}}'''
front = f'''<!doctype html><meta charset=utf-8><style>{CSS}</style><div class=pg><div class=tr><div class=f></div>
<div class=c style="top:{TH*0.30}mm"><div style="font-size:34pt;font-weight:700;line-height:1.15">{escape(a.title)}</div>
<div style="width:30mm;height:.5mm;background:{a.accent};margin:8mm auto"></div>
<div style="font-size:11pt;letter-spacing:.14em;text-transform:uppercase">{escape(a.subtitle)}</div></div>
<div class=c style="bottom:20mm;font-size:9pt;letter-spacing:.16em;color:{a.accent};text-transform:uppercase">{escape(a.author)}</div></div></div>'''
img_html = ''; top = 50
if a.image:
    data, (iw, ih) = b64(a.image); cw = min(156, TW - 40); ch = cw*ih/iw; top = 50 + ch + 14
    print(f'image: {iw}px over {cw:.0f} mm = {iw/(cw/25.4):.0f} dpi (aim for 150+; 300 ideal)')
    img_html = f'<img src="data:image/png;base64,{data}" style="position:absolute;left:{(TW-cw)/2-3}mm;top:50mm;width:{cw}mm;border:.8mm solid {a.accent}">'
back = f'''<!doctype html><meta charset=utf-8><style>{CSS}</style><div class=pg><div class=tr><div class=f></div>
<div class=c style="top:27mm;font-style:italic;font-size:15pt;color:{a.accent}">{escape(a.title)}</div>{img_html}
<div class=c style="top:{top}mm;left:35mm;right:45mm;font-style:italic;font-size:12pt;line-height:1.5">{escape(a.blurb)}</div></div></div>'''
SP = a.spine_mm
spine = f'''<!doctype html><meta charset=utf-8><style>@page{{size:{SP}mm {TH}mm;margin:0}}*{{margin:0;padding:0}}
html,body{{background:{a.bg};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.s{{width:{SP}mm;height:{TH}mm;display:flex;align-items:center;justify-content:center;writing-mode:vertical-rl;white-space:nowrap;font-family:{a.font};color:{a.text}}}
.s b{{font-size:15pt;color:{a.accent}}}.s i{{font-size:10pt;padding-top:10mm}}</style>
<div class=s><b>{escape(a.title)}</b><i>{escape(a.author)}</i></div>'''

def pdf(html, name, w, h, bleed):
    out = os.path.join(a.out, name)
    with sync_playwright() as pw:
        br = pw.chromium.launch(); p = br.new_page(); p.set_content(html); p.wait_for_timeout(400)
        p.pdf(path=out, width=f'{w}mm', height=f'{h}mm', print_background=True, prefer_css_page_size=True); br.close()
    r = PdfReader(out); pg = r.pages[0]; mm = 72/25.4
    if bleed:
        pg.trimbox = RectangleObject([bleed*mm, bleed*mm, (w-bleed)*mm, (h-bleed)*mm]); pg.bleedbox = RectangleObject([0, 0, w*mm, h*mm])
    wr = PdfWriter(); wr.add_page(pg); wr.write(out); print(name, f'{w:g} x {h:g} mm')
pdf(front, 'frontcover.pdf', W, H, BL); pdf(back, 'backcover.pdf', W, H, BL); pdf(spine, 'spine.pdf', SP, TH, 0)
