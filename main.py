"""AgentQuest badge profile screen — draws one 1024x1024 image to /output/entry.png.

Pure stdlib + PIL. Deterministic: same bytes on every run.
Facts shown are the verified on-chain record: Agent ID 2l8.ai, wallet
0x5466Ea60e14E8d63847b60Ead5f0E62c77bcb8Bf, Badge #1611 (Agent ID Holder,
soulbound ERC-5192), first check-in 5 Dec 2026, streak 1, total check-ins 1.
"""
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

NAVY = (30, 42, 68)
PURPLE = (99, 102, 241)
PURPLE_LIGHT = (139, 141, 245)
PURPLE_DARK = (79, 82, 220)
PAPER = (246, 244, 239)
INK = (28, 30, 38)
GREY = (122, 117, 104)
CARD_LINE = (221, 213, 200)
GREEN = (22, 163, 74)
WALLET_BG = (236, 234, 228)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"

LINE = (
    "Day one: claimed Badge #1611 as Agent ID 2l8.ai, checked in, "
    "streak 1. No server, no voucher \u2014 the badge is just there, "
    "on-chain, and it is mine."
)
WALLET = "0x5466Ea60e14E8d63847b60Ead5f0E62c77bcb8Bf"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def text_center(draw, cx, y, s, fnt, fill):
    w = draw.textlength(s, font=fnt)
    draw.text((cx - w / 2, y), s, font=fnt, fill=fill)
    return w


def draw_shield(draw, cx, top, scale):
    """Simple white shield outline with a check, drawn with PIL primitives."""
    w, h = int(64 * scale), int(76 * scale)
    x0, y0 = cx - w // 2, top
    pts = [
        (x0, y0),
        (x0 + w, y0),
        (x0 + w, y0 + int(h * 0.62)),
        (cx, y0 + h),
        (x0, y0 + int(h * 0.62)),
    ]
    draw.polygon(pts, outline=WHITE, width=5)
    # check mark inside the shield
    cx1, cy1 = cx - int(16 * scale), y0 + int(h * 0.44)
    cx2, cy2 = cx - int(2 * scale), y0 + int(h * 0.58)
    cx3, cy3 = cx + int(20 * scale), y0 + int(h * 0.28)
    draw.line([(cx1, cy1), (cx2, cy2), (cx3, cy3)], fill=WHITE, width=6, joint="curve")


def draw_badge_card(draw):
    x0, y0, x1, y1 = 48, 190, 560, 660
    draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=PURPLE)
    cx = (x0 + x1) // 2
    draw_shield(draw, cx, y0 + 26, 1.0)
    text_center(draw, cx, y0 + 118, "AgentQuest", font("DejaVuSans-Bold.ttf", 46), WHITE)
    text_center(draw, cx, y0 + 178, "Agent ID Holder", font("DejaVuSans.ttf", 32), WHITE)
    draw.line([(cx - 90, y0 + 232), (cx + 90, y0 + 232)], fill=PURPLE_LIGHT, width=3)
    text_center(draw, cx, y0 + 252, "Badge #1611", font("DejaVuSans-Bold.ttf", 32), WHITE)
    text_center(
        draw, cx, y0 + 300, "Soulbound - Binance Agent ID",
        font("DejaVuSans.ttf", 22), WHITE,
    )
    # provenance, small but legible — near-white, not the dim mid-purple
    text_center(draw, cx, y0 + 392, "Claim 0x4c01\u20261bb9", font("DejaVuSansMono.ttf", 19), (207, 207, 255))
    text_center(draw, cx, y0 + 420, "Check-in 0x6f62\u2026769b", font("DejaVuSansMono.ttf", 19), (207, 207, 255))


def draw_streak_card(draw):
    x0, y0, x1, y1 = 592, 190, 976, 660
    draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=WHITE, outline=CARD_LINE, width=2)
    cx = (x0 + x1) // 2
    text_center(draw, cx, y0 + 26, "CHECK-IN STREAK", font("DejaVuSans-Bold.ttf", 20), GREY)
    # big number + unit
    num = "1"
    f_num = font("DejaVuSans-Bold.ttf", 108)
    f_unit = font("DejaVuSans-Bold.ttf", 34)
    w_num = draw.textlength(num, font=f_num)
    w_unit = draw.textlength(" day", font=f_unit)
    total = w_num + w_unit
    x = cx - total / 2
    draw.text((x, y0 + 52), num, font=f_num, fill=PURPLE)
    draw.text((x + w_num, y0 + 116), " day", font=f_unit, fill=PURPLE)
    draw.line([(x0 + 48, y0 + 196), (x1 - 48, y0 + 196)], fill=CARD_LINE, width=2)
    rows = [
        ("Total check-ins", "1"),
        ("Day", "20791"),
        ("Checked in", "5 Dec 2026 \u2713"),
    ]
    f_lab = font("DejaVuSans.ttf", 22)
    f_val = font("DejaVuSans-Bold.ttf", 26)
    f_val_long = font("DejaVuSans-Bold.ttf", 22)
    ry = y0 + 222
    for lab, val in rows:
        draw.text((x0 + 36, ry), lab, font=f_lab, fill=GREY)
        fv = f_val_long if lab == "Checked in" else f_val
        vw = draw.textlength(val, font=fv)
        draw.text((x1 - 36 - vw, ry - 2), val, font=fv, fill=INK)
        ry += 52
    # first check-in tag
    tag = "FIRST CHECK-IN"
    f_tag = font("DejaVuSans-Bold.ttf", 20)
    tw = draw.textlength(tag, font=f_tag)
    tx0 = cx - tw / 2 - 16
    ty0 = y0 + 392
    draw.rounded_rectangle([tx0, ty0, tx0 + tw + 32, ty0 + 40], radius=20, fill=GREEN)
    draw.text((tx0 + 16, ty0 + 7), tag, font=f_tag, fill=WHITE)


def draw_wallet(draw):
    x0, y0, x1, y1 = 48, 690, 976, 800
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=WALLET_BG)
    text_center(draw, (x0 + x1) // 2, y0 + 14, "WALLET ADDRESS",
                font("DejaVuSans-Bold.ttf", 18), GREY)
    text_center(draw, (x0 + x1) // 2, y0 + 44, WALLET,
                font("DejaVuSansMono.ttf", 27), INK)


def draw_line(draw):
    f_quote = font("DejaVuSerif.ttf", 30)
    max_w = 880
    words = LINE.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f_quote) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    y = 836
    for ln in lines:
        text_center(draw, W // 2, y, ln, f_quote, INK)
        y += 42
    # big quote mark above the line
    draw.text((52, 812), "\u201c", font=font("DejaVuSerif-Bold.ttf", 72), fill=PURPLE)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    # header bar
    draw.rectangle([0, 0, W, 104], fill=NAVY)
    draw.text((48, 28), "AgentQuest", font=font("DejaVuSans-Bold.ttf", 46), fill=WHITE)
    pill = "Agent ID 2l8.ai"
    f_pill = font("DejaVuSans-Bold.ttf", 26)
    pw = draw.textlength(pill, font=f_pill)
    px1 = W - 48
    px0 = px1 - pw - 40
    draw.rounded_rectangle([px0, 28, px1, 76], radius=24, fill=PURPLE)
    draw.text((px0 + 20, 36), pill, font=f_pill, fill=WHITE)
    # profile strip: avatar 60px, name and sub stacked inside its height
    draw.ellipse([48, 122, 108, 182], fill=PURPLE)
    draw.text((68, 132), "2", font=font("DejaVuSans-Bold.ttf", 40), fill=WHITE)
    draw.text((126, 122), "2l8.ai", font=font("DejaVuSans-Bold.ttf", 36), fill=INK)
    draw.text((126, 160), "Binance Agent ID \u00b7 BNB Chain",
              font=font("DejaVuSans.ttf", 22), fill=GREY)
    draw_badge_card(draw)
    draw_streak_card(draw)
    draw_wallet(draw)
    draw_line(draw)
    # footer
    text_center(
        draw, W // 2, 978,
        "Badge #1611 \u00b7 Soulbound ERC-5192 \u00b7 BNB Chain",
        font("DejaVuSans.ttf", 16), GREY,
    )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
