"""The "lucky pull" package sticker: a friendlier sticker for the envelope (Nov 29, 2026).

    py -3 scripts/shop-lucky-sticker.py      writes print/lucky-sticker-sheet.png and .pdf, and lucky-sticker.png (one)

Sixteen to a 4x6 label, each 1 x 1.5 in (Juan: the first, 2 x 3 in, was too big; "like 1/4 the size").

Juan asked for "a cute design" that asks buyers to rate him and to reach out, and for it to be gambling themed since not
every card is MMA. One idea: a box of cards with a face, three cards fanning out of it with the hit in the middle (Juan
swapped the first slot machine for this), for the pack-ripping "you pulled a hit". Under it: "Rate me" with five stars to fill in, "Problem? I'll make it right"
(heads off a bad rating), and the QR code to /shop/thanks/ with the coupon from `shop_coupon` in _config.yml.
The coupon is for everyone who buys, never for feedback: eBay forbids rewarding a rating, so the two stay apart.

Each sticker is for the Rongta thermal printer (203 dpi, one ink). The drawing is an SVG page that Edge
renders at 4x; it is brought down to the printer's own dots and cut to pure black and white (grey speckles on thermal
paper; white letters on black fill in on the Rongta, so all the words are black on white), then the QR code is pasted in whole dots so phones read it. Print it from the Rongta app at 100%, 4x6.
print/ is never committed.
"""
import os
import re
import subprocess

import qrcode
import yaml
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "print")
DPI = 203
W, H = 203, 304                  # one sticker, 1 x 1.5 in, in printer dots (= CSS px here)
SHEET = (812, 1218)              # 4 x 6 in: 4 across, 4 down
COLS = ROWS = 4
M = 7                           # margin inside each sticker, room for a wobbly cut
EDGE = next(p for p in ("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
                        "C:/Program Files/Microsoft/Edge/Application/msedge.exe") if os.path.exists(p))


def config():
    with open(os.path.join(ROOT, "_config.yml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def qr_image(url):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=3, border=2)
    q.add_data(url)
    q.make(fit=True)
    return q.make_image(fill_color="black", back_color="white").get_image().convert("1")


def star(cx, cy, r, ri=None):
    import math
    ri = ri or r * 0.45
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i)
        rr = r if i % 2 == 0 else ri
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)


def sparkle(cx, cy, r):
    return (f"M{cx},{cy - r} Q{cx + r * .18},{cy - r * .18} {cx + r},{cy} Q{cx + r * .18},{cy + r * .18} {cx},{cy + r} "
            f"Q{cx - r * .18},{cy + r * .18} {cx - r},{cy} Q{cx - r * .18},{cy - r * .18} {cx},{cy - r}Z")


def chip(cx, r=14):
    """A poker chip: a ring, six edge spots, an inner ring. Drawn as an outline, like stars waiting to be given."""
    import math
    spots = "".join(
        f'<rect x="{cx - 2.5:.1f}" y="{-r - 0.5:.1f}" width="5" height="7" transform="rotate({60 * i} {cx} 0)"/>'
        for i in range(6))
    _ = math
    return (f'<g><circle cx="{cx}" cy="0" r="{r}" fill="#fff" stroke="#000" stroke-width="3"/>{spots}'
            f'<circle cx="{cx}" cy="0" r="{r * .5:.1f}" fill="none" stroke="#000" stroke-width="2.5"/></g>')


def machine():
    """The mascot: a box of cards with a face, flaps open, three cards fanning out with the hit (a big star) in the
    middle. Thick, simple lines only: anything fine fills in on the thermal printer. viewBox 0 0 300 230."""
    def card(angle, inner):
        return (f'<g transform="rotate({angle} 150 150)"><rect x="122" y="2" width="56" height="86" rx="7" fill="#fff" '
                f'stroke="#000" stroke-width="6"/>{inner}</g>')
    side = '<rect x="132" y="12" width="36" height="66" rx="3" fill="none" stroke="#000" stroke-width="3"/>'
    hit = f'<polygon points="{star(150, 44, 21, 9.5)}"/>'
    sparks = "".join(f'<path d="{sparkle(x, y, r)}"/>' for x, y, r in
                     ((46, 150, 16), (256, 140, 13)))
    return f'''<svg viewBox="0 0 300 230" xmlns="http://www.w3.org/2000/svg" class="art">
  {sparks}
  <!-- feet -->
  <ellipse cx="118" cy="214" rx="15" ry="8"/><ellipse cx="182" cy="214" rx="15" ry="8"/>
  <!-- cards fanning out of the box -->
  {card(-20, side)}{card(20, side)}{card(0, hit)}
  <!-- flaps -->
  <path d="M84 92 L56 64 L112 60 L128 92 Z" fill="#fff" stroke="#000" stroke-width="6" stroke-linejoin="round"/>
  <path d="M216 92 L244 64 L188 60 L172 92 Z" fill="#fff" stroke="#000" stroke-width="6" stroke-linejoin="round"/>
  <!-- the box -->
  <rect x="80" y="90" width="140" height="118" rx="14" fill="#fff" stroke="#000" stroke-width="7"/>
  <!-- face -->
  <ellipse cx="128" cy="140" rx="9" ry="11"/><ellipse cx="172" cy="140" rx="9" ry="11"/>
  <circle cx="125" cy="136" r="3.5" fill="#fff"/><circle cx="169" cy="136" r="3.5" fill="#fff"/>
  <path d="M136 156 Q150 176 164 156 Z" stroke="#000" stroke-width="4" stroke-linejoin="round"/>
</svg>'''


# The layout, in printer dots. The sticker is drawn as a trading card (you pulled a hit; the sticker is the card): a
# rounded frame, the mascot as its picture, the headline as its nameplate and five rarity stars to fill in. A rule
# splits the front (art, name, rating) from the back (the QR code and the offer), and the card's fine print along the
# bottom says I'll make it right. One centred column, one type scale: the headline leads, the offer second.
FRAME = 4            # frame inset from the cut
QR_TOP = 166         # where the QR code's image starts (its 2-module white border included)
QR_LEFT = 12


def stars_svg(n=5, r=8.5, gap=5):
    w = n * 2 * r + (n - 1) * gap
    pts = "".join(f'<polygon points="{star(r + i * (2 * r + gap), r + 0.5, r, r * 0.45)}" fill="#fff" stroke="#000" '
                  f'stroke-width="2.6" stroke-linejoin="round"/>' for i in range(n))
    return f'<svg class="stars" viewBox="-2 -2 {w + 4} {2 * r + 5}" width="{w + 4}" height="{2 * r + 5}">{pts}</svg>'


def page(cfg, qr_px):
    # Every word is Anton at 14 dots or more: the Nov 29 test prints showed anything smaller, or any white-on-black
    # lettering, comes out rough on the thermal printer. The code and its terms live on /shop/thanks/.
    k = cfg.get("shop_coupon") or {}
    code = (k.get("code") or "").strip()
    off = re.search(r"(\d+%)\s*off", k.get("offer") or "", re.I)
    if code and off:
        deal = f'<p class="scan">SCAN FOR</p><p class="pct">{off.group(1)}</p><p class="off">OFF</p>'
    else:
        deal = '<p class="scan">SCAN FOR</p><p class="off">MORE</p><p class="off">CARDS</p>'
    fonts = "file:///" + os.path.abspath(os.path.join(ROOT, "assets", "fonts")).replace("\\", "/")
    house_top = QR_TOP + qr_px + 1
    return f"""<!doctype html><meta charset="utf-8"><style>
@font-face {{ font-family: Anton; src: url("{fonts}/anton.woff2"); }}
html, body {{ margin: 0; background: #fff; }}
.s {{ position: relative; width: {W}px; height: {H}px; color: #000; font-family: Anton; text-align: center; overflow: hidden; }}
.s p {{ margin: 0; }}
.frame {{ position: absolute; inset: {FRAME}px; border: 3px solid #000; border-radius: 12px; }}
.front {{ position: absolute; left: {FRAME + 3}px; right: {FRAME + 3}px; top: {FRAME + 5}px; }}
.art {{ display: block; width: 116px; height: 89px; margin: 0 auto; }}
h1 {{ margin: 1px 0 0; font: 22px/1 Anton; letter-spacing: .01em; }}
.rate {{ display: flex; align-items: center; justify-content: center; gap: 6px; margin-top: 6px; }}
.ask {{ font: 16px/1 Anton; letter-spacing: .06em; }}
.stars {{ display: block; }}
.rule {{ position: absolute; left: {FRAME + 10}px; right: {FRAME + 10}px; top: {QR_TOP - 5}px; border-top: 2px solid #000; }}
.qr {{ position: absolute; left: {QR_LEFT}px; top: {QR_TOP}px; width: {qr_px}px; height: {qr_px}px; }}
.deal {{ position: absolute; left: {QR_LEFT + qr_px}px; right: {FRAME + 6}px; top: {QR_TOP}px; height: {qr_px}px;
        display: flex; flex-direction: column; justify-content: center; }}
.scan {{ font: 14px/1 Anton; letter-spacing: .08em; }}
.pct {{ font: 36px/1 Anton; margin-top: 4px !important; }}
.off {{ font: 22px/1 Anton; letter-spacing: .06em; }}
.house {{ position: absolute; left: 0; right: 0; top: {house_top}px; font: 14px/1 Anton; letter-spacing: .03em; white-space: nowrap; }}
</style>
<div class="s">
  <div class="frame"></div>
  <div class="front">
    {machine()}
    <h1>YOU PULLED A HIT!</h1>
    <div class="rate"><p class="ask">RATE ME</p>{stars_svg()}</div>
  </div>
  <div class="rule"></div>
  <div class="qr"></div>
  <div class="deal">{deal}</div>
  <p class="house">PROBLEM? I'LL MAKE IT RIGHT</p>
</div>"""


def render(html):
    path = os.path.join(OUT, "lucky-sticker.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    shot = os.path.join(OUT, "lucky-sticker-4x.png")
    # Playwright driving the installed Edge (Dec 17, 2026: Edge's own --screenshot stopped writing a file).
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="msedge")
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=4)
        pg.goto("file:///" + path.replace("\\", "/"))
        pg.evaluate("document.fonts.ready")
        pg.screenshot(path=shot)
        b.close()
    big = Image.open(shot).convert("L").crop((0, 0, W * 4, H * 4))
    os.remove(shot)
    # Down to the printer's dots, then pure black and white.
    return big.resize((W, H), Image.LANCZOS).point(lambda v: 255 if v > 110 else 0).convert("1")


def sheet(one):
    img = Image.new("1", SHEET, 1)
    for r in range(ROWS):
        for c in range(COLS):
            img.paste(one, (c * W, r * H))
    d = ImageDraw.Draw(img)
    for i in range(1, COLS):                                   # cut lines between them, never through one
        for t in range(0, ROWS * H, 12):
            d.line([(i * W, t), (i * W, min(t + 6, ROWS * H))], fill=0, width=1)
    for i in range(1, ROWS + 1):
        for t in range(0, SHEET[0], 12):
            d.line([(t, min(i * H, SHEET[1] - 1)), (min(t + 6, SHEET[0]), min(i * H, SHEET[1] - 1))], fill=0, width=1)
    return img


def main():
    cfg = config()
    os.makedirs(OUT, exist_ok=True)
    qr = qr_image(cfg["url"].rstrip("/") + "/shop/thanks/")
    one = render(page(cfg, qr.width))
    one.paste(qr, (QR_LEFT, QR_TOP))
    one.save(os.path.join(OUT, "lucky-sticker.png"), dpi=(DPI, DPI))
    s = sheet(one)
    s.save(os.path.join(OUT, "lucky-sticker-sheet.png"), dpi=(DPI, DPI))
    s.convert("L").save(os.path.join(OUT, "lucky-sticker-sheet.pdf"), resolution=DPI)
    print(os.path.join(OUT, "lucky-sticker-sheet.png"))


if __name__ == "__main__":
    main()
