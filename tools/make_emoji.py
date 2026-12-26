"""Generates Syntax custom emoji (Telegram Premium pack + forum topic icons).

Usage: python3 tools/make_emoji.py
Requires Pillow and DejaVu fonts.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "emoji")

INK = (20, 17, 13, 255)
PAPER = (232, 222, 201, 255)
CREAM = (243, 235, 219, 255)
SAND = (185, 166, 135, 255)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W = 512  # draw at 512, export at 100
K = W / 100


def sc(v):
    return v * K


def box(x1, y1, x2, y2):
    return [sc(x1), sc(y1), sc(x2), sc(y2)]


def font(size):
    return ImageFont.truetype(FONT_BOLD, int(size * K))


def star(draw, cx, cy, r, fill, points=4, inner=0.32):
    poly = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rad = r if i % 2 == 0 else r * inner
        poly.append((sc(cx + math.cos(ang) * rad), sc(cy + math.sin(ang) * rad)))
    draw.polygon(poly, fill=fill)


def centered(draw, text, cx, cy, fnt, fill):
    b = draw.textbbox((0, 0), text, font=fnt)
    w, h = b[2] - b[0], b[3] - b[1]
    draw.text((sc(cx) - w / 2 - b[0], sc(cy) - h / 2 - b[1]), text, font=fnt, fill=fill)


def new_tile(invert=False):
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(5, 5, 95, 95), radius=sc(23), fill=INK if invert else CREAM)
    return img, d


def letter(ch, invert=False):
    img, d = new_tile(invert)
    centered(d, ch, 50, 50, font(70), CREAM if invert else INK)
    return img


def i_star():
    img, d = new_tile()
    star(d, 50, 50, 33, INK)
    star(d, 50, 50, 10, CREAM)
    return img


def i_planet():
    img, d = new_tile(invert=True)
    d.ellipse(box(30, 30, 70, 70), fill=CREAM)
    ring = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse(box(12, 40, 88, 60), outline=SAND, width=int(sc(6)))
    ring = ring.rotate(-22, resample=Image.BICUBIC, center=(W / 2, W / 2))
    img.alpha_composite(ring)
    d = ImageDraw.Draw(img)
    # cut ring behind planet front half
    d.ellipse(box(30, 30, 70, 70), fill=CREAM)
    star(d, 50, 50, 14, INK)
    front = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    fd = ImageDraw.Draw(front)
    fd.ellipse(box(12, 40, 88, 60), outline=SAND, width=int(sc(6)))
    # keep only lower half of ring (front)
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.pieslice(box(12, 20, 88, 80), 0, 180, fill=255)
    front.putalpha(Image.composite(front.getchannel("A"), Image.new("L", (W, W), 0), mask))
    front = front.rotate(-22, resample=Image.BICUBIC, center=(W / 2, W / 2))
    img.alpha_composite(front)
    return img


def i_terminal():
    img, d = new_tile(invert=True)
    d.rounded_rectangle(box(12, 24, 88, 76), radius=sc(8), fill=INK)
    centered(d, ">_", 50, 50, font(34), CREAM)
    return img


def i_code():
    img, d = new_tile()
    centered(d, "</>", 50, 50, font(36), INK)
    return img


def i_bolt():
    img, d = new_tile()
    d.polygon(
        [
            (sc(58), sc(10)),
            (sc(24), sc(55)),
            (sc(46), sc(55)),
            (sc(40), sc(90)),
            (sc(76), sc(44)),
            (sc(54), sc(44)),
        ],
        fill=INK,
    )
    return img


def i_gear():
    img, d = new_tile()
    for i in range(8):
        ang = i * math.pi / 4
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for x, y in ((33, -6), (46, -6), (46, 6), (33, 6)):
            pts.append((sc(50 + x * ca - y * sa), sc(50 + x * sa + y * ca)))
        d.polygon(pts, fill=INK)
    d.ellipse(box(20, 20, 80, 80), fill=INK)
    d.ellipse(box(38, 38, 62, 62), fill=CREAM)
    return img


def i_shield():
    img, d = new_tile()
    pts = [
        (50, 12),
        (82, 24),
        (80, 56),
        (50, 88),
        (20, 56),
        (18, 24),
    ]
    d.polygon([(sc(x), sc(y)) for x, y in pts], fill=INK)
    d.line(
        [(sc(34), sc(50)), (sc(46), sc(62)), (sc(68), sc(38))],
        fill=CREAM,
        width=int(sc(8)),
        joint="curve",
    )
    return img


def i_moon():
    img, d = new_tile(invert=True)
    d.ellipse(box(22, 20, 78, 76), fill=CREAM)
    d.ellipse(box(40, 10, 90, 60), fill=INK)
    star(d, 36, 62, 11, SAND)
    return img


def i_crown():
    img, d = new_tile()
    d.polygon(
        [
            (sc(16), sc(70)),
            (sc(14), sc(28)),
            (sc(32), sc(46)),
            (sc(50), sc(22)),
            (sc(68), sc(46)),
            (sc(86), sc(28)),
            (sc(84), sc(70)),
        ],
        fill=INK,
    )
    d.rounded_rectangle(box(16, 72, 84, 82), radius=sc(3), fill=SAND)
    return img


def i_trash():
    img, d = new_tile()
    d.rounded_rectangle(box(42, 16, 58, 26), radius=sc(3), fill=INK)
    d.rounded_rectangle(box(22, 26, 78, 34), radius=sc(3), fill=INK)
    d.polygon(
        [
            (sc(28), sc(38)),
            (sc(72), sc(38)),
            (sc(67), sc(86)),
            (sc(33), sc(86)),
        ],
        fill=INK,
    )
    for x in (42, 50, 58):
        d.line([(sc(x), sc(46)), (sc(x), sc(78))], fill=CREAM, width=int(sc(4)))
    return img


def i_offtopic():
    img, d = new_tile()
    d.rounded_rectangle(box(44, 14, 88, 46), radius=sc(9), fill=SAND)
    d.polygon([(sc(70), sc(44)), (sc(84), sc(54)), (sc(82), sc(44))], fill=SAND)
    d.rounded_rectangle(box(12, 36, 68, 78), radius=sc(10), fill=INK)
    d.polygon([(sc(24), sc(76)), (sc(14), sc(88)), (sc(36), sc(78))], fill=INK)
    for x in (28, 40, 52):
        d.ellipse(box(x - 4, 53, x + 4, 61), fill=CREAM)
    return img


def i_support():
    img, d = new_tile()
    d.ellipse(box(22, 22, 78, 78), outline=INK, width=int(sc(13)))
    for a in (0, 90, 180, 270):
        d.arc(box(22, 22, 78, 78), a - 22, a + 22, fill=SAND, width=int(sc(13)))
    return img


def i_bugs():
    img, d = new_tile()
    # legs
    for y, dy in ((48, -10), (58, 0), (68, 10)):
        d.line([(sc(36), sc(y)), (sc(16), sc(y + dy))], fill=INK, width=int(sc(6)))
        d.line([(sc(64), sc(y)), (sc(84), sc(y + dy))], fill=INK, width=int(sc(6)))
    # antennae
    d.line([(sc(44), sc(28)), (sc(34), sc(14))], fill=INK, width=int(sc(5)))
    d.line([(sc(56), sc(28)), (sc(66), sc(14))], fill=INK, width=int(sc(5)))
    d.ellipse(box(34, 44, 66, 84), fill=INK)
    d.ellipse(box(38, 24, 62, 46), fill=INK)
    d.line([(sc(50), sc(50)), (sc(50), sc(78))], fill=SAND, width=int(sc(4)))
    for x in (42, 58):
        d.ellipse(box(x - 5, 36, x + 5, 44), fill=CREAM)
    return img


def i_ideas():
    img, d = new_tile(invert=True)
    d.ellipse(box(26, 16, 74, 62), fill=CREAM)
    d.rounded_rectangle(box(38, 58, 62, 74), radius=sc(5), fill=CREAM)
    d.rounded_rectangle(box(40, 78, 60, 86), radius=sc(3), fill=SAND)
    d.line([(sc(50), sc(28)), (sc(50), sc(50))], fill=INK, width=int(sc(6)))
    d.line([(sc(50), sc(50)), (sc(58), sc(50))], fill=INK, width=int(sc(6)))
    return img


def i_commit():
    img, d = new_tile()
    d.line([(sc(50), sc(12)), (sc(50), sc(36))], fill=INK, width=int(sc(7)))
    d.line([(sc(50), sc(64)), (sc(50), sc(88))], fill=INK, width=int(sc(7)))
    d.ellipse(box(32, 34, 68, 66), outline=INK, width=int(sc(8)), fill=CREAM)
    d.ellipse(box(44, 44, 56, 56), fill=SAND)
    return img


def i_info():
    img, d = new_tile()
    d.ellipse(box(18, 18, 82, 82), outline=INK, width=int(sc(8)))
    d.ellipse(box(45, 28, 55, 38), fill=INK)
    d.rounded_rectangle(box(45, 44, 55, 70), radius=sc(4), fill=INK)
    return img


def i_faq():
    img, d = new_tile()
    d.rounded_rectangle(box(14, 16, 86, 70), radius=sc(12), outline=INK, width=int(sc(7)))
    d.polygon([(sc(32), sc(68)), (sc(30), sc(86)), (sc(48), sc(68))], fill=INK)
    centered(d, "?", 50, 43, font(36), INK)
    return img


EMOJI = [
    ("01_star", i_star),
    ("02_planet", i_planet),
    ("03_s", lambda: letter("S")),
    ("04_y", lambda: letter("Y")),
    ("05_n", lambda: letter("N")),
    ("06_t", lambda: letter("T")),
    ("07_a", lambda: letter("A")),
    ("08_x", lambda: letter("X")),
    ("09_terminal", i_terminal),
    ("10_code", i_code),
    ("11_bolt", i_bolt),
    ("12_gear", i_gear),
    ("13_shield", i_shield),
    ("14_moon", i_moon),
    ("15_crown", i_crown),
    ("16_trash", i_trash),
    ("17_offtopic", i_offtopic),
    ("18_support", i_support),
    ("19_bugs", i_bugs),
    ("20_ideas", i_ideas),
    ("21_commit", i_commit),
    ("22_info", i_info),
    ("23_faq", i_faq),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    imgs = []
    for name, fn in EMOJI:
        img = fn()
        img.resize((100, 100), Image.LANCZOS).save(
            os.path.join(OUT, name + ".webp"), "WEBP", quality=95, lossless=False
        )
        imgs.append((name, img))

    cols = 6
    rows = math.ceil(len(imgs) / cols)
    pad = 24
    cell = 180
    sheet = Image.new("RGBA", (cols * cell + pad, rows * cell + pad), PAPER)
    for i, (name, img) in enumerate(imgs):
        x = (i % cols) * cell + pad // 2
        y = (i // cols) * cell + pad // 2
        sheet.alpha_composite(img.resize((140, 140), Image.LANCZOS), (x + 8, y + 8))
    sheet.convert("RGB").save(os.path.join(OUT, "preview.png"))
    print("готово:", OUT, len(imgs), "эмодзи")


if __name__ == "__main__":
    main()
