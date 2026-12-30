"""Generates Syntax brand images (logo, avatar, banner, message cards).

Usage: python3 tools/make_brand_media.py
Requires Pillow and DejaVu fonts.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
MEDIA = os.path.join(ASSETS, "media")

INK = (20, 17, 13)
PAPER = (232, 222, 201)
CREAM = (243, 235, 219)
SAND = (185, 166, 135)

def _pick_font(candidates):
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("No suitable font found")


FONT_BOLD = _pick_font([
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
])
FONT_REG = _pick_font([
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
])

REPO = "github.com/qeskabeep/syntax"


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def star(draw, cx, cy, r, fill, points=4, inner=0.32):
    poly = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rad = r if i % 2 == 0 else r * inner
        poly.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    draw.polygon(poly, fill=fill)


def centered(draw, text, cx, cy, fnt, fill):
    box = draw.textbbox((0, 0), text, font=fnt)
    w = box[2] - box[0]
    h = box[3] - box[1]
    draw.text((cx - w / 2 - box[0], cy - h / 2 - box[1]), text, font=fnt, fill=fill)


def logo(size, bg=INK, fg=CREAM, sub=None, sub_color=SAND):
    img = Image.new("RGB", (size, size), bg)
    d = ImageDraw.Draw(img)
    k = size / 1000
    star(d, size / 2, 250 * k, 120 * k, fg)
    centered(d, "syntax", size / 2, 520 * k, font(int(210 * k)), fg)
    d.rectangle(
        [size / 2 - 190 * k, 660 * k, size / 2 + 190 * k, 660 * k + 12 * k], fill=fg
    )
    if sub:
        centered(d, sub, size / 2, 740 * k, font(int(44 * k), False), sub_color)
    return img


def banner():
    img = Image.new("RGB", (1280, 400), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 360, 1280, 400], fill=INK)
    centered(d, "syntax 2.3.0  ·  " + REPO, 640, 380, font(20, False), SAND)

    d.text((70, 92), "syntax", font=font(196), fill=INK)
    d.text((76, 300), "юзербот для Telegram", font=font(34, False), fill=INK)
    star(d, 1040, 175, 118, INK)
    star(d, 1040, 175, 34, PAPER)
    return img


def card(title, subtitle):
    img = Image.new("RGB", (1280, 720), PAPER)
    d = ImageDraw.Draw(img)

    # top brand strip
    star(d, 86, 78, 26, INK)
    d.text((128, 52), "syntax", font=font(52), fill=INK)
    d.text((1280 - 430, 66), REPO, font=font(26, False), fill=INK)

    d.rectangle([0, 650, 1280, 720], fill=INK)
    star(d, 430, 686, 12, SAND)
    centered(d, "syntax  ·  telegram userbot", 660, 685, font(24, False), SAND)

    star(d, 1110, 470, 150, SAND)
    star(d, 1110, 470, 45, PAPER)

    size = 124
    while size > 40:
        box = d.textbbox((0, 0), title, font=font(size))
        if box[2] - box[0] <= 800:
            break
        size -= 4
    d.text((86, 250 + (124 - size) // 2), title, font=font(size), fill=INK)
    if subtitle:
        d.text((92, 410), subtitle, font=font(40, False), fill=INK)
    d.rectangle([92, 470, 420, 480], fill=INK)
    return img


def main():
    os.makedirs(MEDIA, exist_ok=True)
    logo(1000, sub="telegram userbot").save(os.path.join(ASSETS, "syntax.png"))
    logo(512, sub="telegram userbot").save(
        os.path.join(ASSETS, "syntax.jpeg"), quality=92
    )
    banner().save(os.path.join(ASSETS, "banner.png"))

    cards = {
        "syntax_installation.jpg": ("установка", "install"),
        "syntax_cmd.jpg": ("команды", "commands"),
        "syntax_started.jpg": ("запущен", "started"),
        "syntax_info.jpg": ("информация", "info"),
        "syntax_ping.jpg": ("пинг", "ping"),
        "syntax_start.jpg": ("старт", "start"),
        "syntax_updated.jpg": ("обновлено", "updated"),
        "syntax_backup.jpg": ("резервная копия", "backup"),
        "syntax_joined.jpg": ("заявка принята", "joined"),
        "syntax_join.jpg": ("новая заявка", "join request"),
        "syntax_declined.jpg": ("заявка отклонена", "declined"),
        "syntax_autoupdate.jpg": ("автообновление", "autoupdate"),
        "syntax_update.jpg": ("обновление", "update"),
        "syntax_support.jpg": ("поддержка", "support chat"),
        "syntax_help.jpg": ("помощь", "help"),
        "syntax_profile.jpg": ("профиль", "profile"),
        "syntax_restart.jpg": ("перезапуск", "restart"),
        "syntax_security.jpg": ("безопасность", "security"),
        "syntax_language.jpg": ("язык", "language"),
        "syntax_prefix.jpg": ("префикс", "prefix"),
        "syntax_modules.jpg": ("модули", "modules"),
        "syntax_version.jpg": ("версия", "version"),
    }
    for name, (title, sub) in cards.items():
        card(title, sub).save(os.path.join(MEDIA, name), quality=88)
    card("syntax", "avatar").save(os.path.join(MEDIA, "syntax.jpg"), quality=88)
    print("готово:", ASSETS)


if __name__ == "__main__":
    main()
