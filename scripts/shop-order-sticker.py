"""The order sticker, second edition (Dec 17, 2026): one sticker on every order, from any store.

    py -3 scripts/shop-order-sticker.py      writes print/order-sticker-sheet.png and .pdf, and order-sticker.png (one)

Same size, printer and rules as the "you pulled a hit" sticker (scripts/shop-lucky-sticker.py, whose drawing it reuses):
1 x 1.5 in, sixteen to a 4x6 label, the Rongta's 203 dpi, pure black and white, every word Anton at 14 dots or more.
What changed, and why:
- The shop's name is on it. The first edition never said who sent the card.
- The rating ask and the scan never sit side by side, so nothing reads as a reward for feedback (eBay forbids that).
  The offer is the store's own deal (up to 20% off more cards, on /shop/thanks/), not a coupon that can end.
- "Problem? Message me first" asks for a message before a case or a bad rating; "I'll make it right" didn't say how.
- The QR code is short (HTTPS://JUANTORRESMI.GITHUB.IO/T/, uppercase so it fits QR's alphanumeric mode): version 2,
  25 modules, printed 4 dots a module with the full 4-module quiet zone, against version 3 at 3 dots and a 2-module
  border before. /T/ is a redirect stub to /shop/thanks/.
print/ is never committed.
"""
import importlib.util
import os

import qrcode

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("lucky", os.path.join(HERE, "shop-lucky-sticker.py"))
lucky = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lucky)

ROOT, OUT, DPI, W, H = lucky.ROOT, lucky.OUT, lucky.DPI, lucky.W, lucky.H
QR_URL = "HTTPS://JUANTORRESMI.GITHUB.IO/T/"
MODULE = 4         # dots per QR module (0.5 mm)
QUIET = 2          # modules of white drawn into the image; the white around it on the sticker makes up the rest
QR_LEFT, QR_TOP = 10, 150


def qr_image():
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=MODULE, border=QUIET)
    q.add_data(QR_URL)
    q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").get_image().convert("1")


def page(qr_px):
    fonts = "file:///" + os.path.abspath(os.path.join(ROOT, "assets", "fonts")).replace("\\", "/")
    F = lucky.FRAME
    return f"""<!doctype html><meta charset="utf-8"><style>
@font-face {{ font-family: Anton; src: url("{fonts}/anton.woff2"); }}
html, body {{ margin: 0; background: #fff; }}
.s {{ position: relative; width: {W}px; height: {H}px; color: #000; font-family: Anton; text-align: center; overflow: hidden; }}
.s p {{ margin: 0; }}
.frame {{ position: absolute; inset: {F}px; border: 3px solid #000; border-radius: 12px; }}
.brand {{ position: absolute; left: 0; right: 0; top: {F + 7}px; font: 14px/1 Anton; letter-spacing: .14em; }}
.art {{ position: absolute; left: 50%; top: {F + 24}px; transform: translateX(-50%); width: 92px; height: 70px; }}
h1 {{ position: absolute; left: 0; right: 0; top: {F + 96}px; margin: 0; font: 22px/1 Anton; letter-spacing: .01em; }}
.rate {{ position: absolute; left: 0; right: 0; top: {F + 122}px; display: flex; align-items: center; justify-content: center; gap: 6px; }}
.ask {{ font: 15px/1 Anton; letter-spacing: .06em; }}
.stars {{ display: block; }}
.rule {{ position: absolute; left: {F + 10}px; right: {F + 10}px; top: {QR_TOP - 3}px; border-top: 2px solid #000; }}
.deal {{ position: absolute; left: {QR_LEFT + qr_px - 2}px; right: {F + 5}px; top: {QR_TOP}px; height: {qr_px}px;
        display: flex; flex-direction: column; justify-content: center; }}
.scan {{ font: 14px/1 Anton; letter-spacing: .1em; }}
.big {{ font: 25px/1 Anton; margin: 3px 0 !important; }}
.more {{ font: 16px/1 Anton; letter-spacing: .08em; }}
.help {{ position: absolute; left: 0; right: 0; top: {QR_TOP + qr_px + 2}px; font: 14px/1 Anton; letter-spacing: .03em; white-space: nowrap; }}
</style>
<div class="s">
  <div class="frame"></div>
  <p class="brand">JUANJULIO CARDS</p>
  {lucky.machine()}
  <h1>YOU PULLED A HIT!</h1>
  <div class="rate"><p class="ask">RATE ME</p>{lucky.stars_svg(r=8)}</div>
  <div class="rule"></div>
  <div class="deal"><p class="scan">SCAN FOR</p><p class="big">DEALS</p><p class="more">&amp; MORE</p></div>
  <p class="help">PROBLEM? MESSAGE ME FIRST</p>
</div>"""


def main():
    os.makedirs(OUT, exist_ok=True)
    qr = qr_image()
    html = page(qr.width)
    path = os.path.join(OUT, "lucky-sticker.html")
    one = lucky.render(html)
    one.paste(qr, (QR_LEFT, QR_TOP))
    os.replace(path, os.path.join(OUT, "order-sticker.html"))
    one.save(os.path.join(OUT, "order-sticker.png"), dpi=(DPI, DPI))
    s = lucky.sheet(one)
    s.save(os.path.join(OUT, "order-sticker-sheet.png"), dpi=(DPI, DPI))
    s.convert("L").save(os.path.join(OUT, "order-sticker-sheet.pdf"), resolution=DPI)
    print(os.path.join(OUT, "order-sticker-sheet.png"), "QR", qr.width, "dots")


if __name__ == "__main__":
    main()
