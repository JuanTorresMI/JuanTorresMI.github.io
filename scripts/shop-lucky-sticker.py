"""The "lucky pull" package sticker: a friendlier sticker for the envelope (Nov 29, 2026).

    py -3 scripts/shop-lucky-sticker.py      writes print/lucky-sticker-sheet.png and .pdf, and lucky-sticker.png (one)

Sixteen to a 4x6 label, each 1 x 1.5 in (Juan: the first, 2 x 3 in, was too big; "like 1/4 the size").

Juan asked for "a cute design" that asks buyers to rate him and to reach out, and for it to be gambling themed since not
every card is MMA. One idea: a slot machine with a face hitting the jackpot (three stars, coins spilling), for the
pack-ripping "you pulled a hit". Under it: the feedback ask with five poker chips for stars, "Bad beat? The house will
make it right" (heads off a bad rating), and the QR code to /shop/thanks/ with the coupon from `shop_coupon` in _config.yml.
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
    """The slot machine. viewBox 0 0 300 230."""
    reels = "".join(f'<polygon points="{star(x, 84, 13)}"/>' for x in (117, 150, 183))
    coins = "".join(
        f'<g transform="rotate({a} {x} {y})"><ellipse cx="{x}" cy="{y}" rx="10" ry="8" fill="#fff" stroke="#000" stroke-width="3"/>'
        f'<ellipse cx="{x}" cy="{y}" rx="4.5" ry="3.5" fill="none" stroke="#000" stroke-width="2"/></g>'
        for x, y, a in ((96, 206, -15), (116, 216, 10), (206, 210, 18), (186, 219, -8), (226, 220, 0)))
    bulbs = "".join(f'<circle cx="{x}" cy="{y}" r="2.3" fill="#fff"/>' for x in range(104, 200, 12) for y in (16,))
    sparks = "".join(f'<path d="{sparkle(x, y, r)}"/>' for x, y, r in
                     ((44, 132, 13), (262, 150, 10), (64, 40, 9), (40, 78, 5), (270, 96, 6), (236, 18, 7)))
    return f'''<svg viewBox="0 0 300 230" xmlns="http://www.w3.org/2000/svg" class="art">
  <path d="M70 224 H230" stroke="#000" stroke-width="3" stroke-linecap="round"/>
  {sparks}
  <!-- legs -->
  <path d="M128 196 L124 212 M172 196 L176 212" stroke="#000" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="119" cy="214" rx="10" ry="5"/><ellipse cx="181" cy="214" rx="10" ry="5"/>
  <!-- lever -->
  <path d="M213 118 H232 V58" fill="none" stroke="#000" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="210" y="108" width="12" height="22" rx="3"/>
  <circle cx="232" cy="48" r="12"/><circle cx="228" cy="44" r="3.5" fill="#fff"/>
  <!-- sign -->
  <rect x="92" y="10" width="116" height="38" rx="10" fill="#fff" stroke="#000" stroke-width="6"/>
  <text x="150" y="45" text-anchor="middle" class="sign">JACKPOT</text>
  <!-- body -->
  <rect x="84" y="46" width="132" height="152" rx="20" fill="#fff" stroke="#000" stroke-width="6"/>
  <rect x="99" y="60" width="102" height="50" rx="8" fill="#fff" stroke="#000" stroke-width="5"/>
  <path d="M133 62 V108 M167 62 V108" stroke="#000" stroke-width="3"/>
  {reels}
  <!-- face -->
  <ellipse cx="129" cy="133" rx="7.5" ry="9.5"/><ellipse cx="171" cy="133" rx="7.5" ry="9.5"/>
  <circle cx="126.5" cy="129.5" r="2.8" fill="#fff"/><circle cx="168.5" cy="129.5" r="2.8" fill="#fff"/>
  <path d="M106 145 l5 -6 M112 147 l5 -6 M183 145 l5 -6 M189 147 l5 -6" stroke="#000" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M138 143 Q150 160 162 143 Z" stroke="#000" stroke-width="3" stroke-linejoin="round"/>
  <!-- tray, coins spilling -->
  <rect x="108" y="168" width="84" height="16" rx="5"/>
  <rect x="116" y="173" width="68" height="5" rx="2" fill="#fff"/>
  {coins}
</svg>'''


def page(cfg, qr_px):
    k = cfg.get("shop_coupon") or {}
    code = (k.get("code") or "").strip()
    off = re.search(r"\d+%\s*off", k.get("offer") or "", re.I)
    least = re.search(r"\$\d+", k.get("offer") or "")
    if code and off:
        deal = (f'<p class="off">{off.group(0).upper()}</p>'
                f'<p class="small">next order{" " + least.group(0) + "+" if least else ""}</p>'
                f'<p class="code"><span>CODE</span>{code}</p>')
    else:
        deal = '<p class="off">MORE</p><p class="small">cards to see</p>'
    chips = "".join(chip(16 + 38 * i) for i in range(5))
    fonts = "file:///" + os.path.abspath(os.path.join(ROOT, "assets", "fonts")).replace("\\", "/")
    return f'''<!doctype html><meta charset="utf-8"><style>
@font-face {{ font-family: Anton; src: url("{fonts}/anton.woff2"); }}
@font-face {{ font-family: Inter; src: url("{fonts}/inter.woff2"); font-weight: 100 900; }}
html, body {{ margin: 0; background: #fff; }}
.s {{ position: relative; width: {W}px; height: {H}px; box-sizing: border-box; padding: {M}px; color: #000;
      font-family: Inter; text-align: center; overflow: hidden; }}
.art {{ display: block; width: 118px; height: 90px; margin: 0 auto; }}
.sign {{ font: 26px Anton; fill: #000; letter-spacing: .06em; }}
h1 {{ margin: 1px 0 0; font: 21px/1 Anton; letter-spacing: .01em; }}
.ask {{ margin: 3px 0 3px; font: 600 12px Inter; }}
.chips {{ display: block; margin: 0 auto; width: 104px; height: 18px; overflow: visible; }}
.beat {{ margin: 3px 0 0; font: 500 10.5px/1.15 Inter; letter-spacing: .02em; }}
.beat b {{ font-weight: 700; }}
.qr {{ position: absolute; left: {M - 2}px; top: {H - M - qr_px + 4}px; width: {qr_px}px; height: {qr_px}px; }}
.deal {{ position: absolute; left: {M + qr_px - 4}px; right: {M}px; top: {H - M - qr_px + 4}px; bottom: {M}px;
        display: flex; flex-direction: column; justify-content: center; }}
.deal p {{ margin: 0; }}
.off {{ font: 24px/1 Anton; }}
.small {{ margin-top: 2px !important; font: 600 10px Inter; letter-spacing: .02em; }}
.code {{ margin-top: 4px !important; padding: 2px 0 3px; border: 2px solid #000; font: 700 11.5px/1.1 Inter; letter-spacing: .03em; }}
.code span {{ display: block; font-size: 9px; letter-spacing: .12em; }}
</style>
<div class="s">
  {machine()}
  <h1>YOU PULLED A HIT!</h1>
  <p class="ask">Love it? Rate me!</p>
  <svg class="chips" viewBox="0 -16 168 32">{chips}</svg>
  <p class="beat"><b>Bad beat?</b> The house will<br>make it right.</p>
  <div class="qr"></div>
  <div class="deal">{deal}</div>
</div>'''


def render(html):
    path = os.path.join(OUT, "lucky-sticker.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    shot = os.path.join(OUT, "lucky-sticker-4x.png")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=4",
                    f"--window-size={W},{H}", "--virtual-time-budget=6000", f"--screenshot={shot}",
                    "file:///" + path.replace("\\", "/")], check=True, capture_output=True)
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
    one.paste(qr, (M - 2, H - M - qr.height + 4))
    one.save(os.path.join(OUT, "lucky-sticker.png"), dpi=(DPI, DPI))
    s = sheet(one)
    s.save(os.path.join(OUT, "lucky-sticker-sheet.png"), dpi=(DPI, DPI))
    s.convert("L").save(os.path.join(OUT, "lucky-sticker-sheet.pdf"), resolution=DPI)
    print(os.path.join(OUT, "lucky-sticker-sheet.png"))


if __name__ == "__main__":
    main()
