#!/usr/bin/env python3
"""AgentQuest badge profile screen — pure stdlib renderer.

Renders a 1024x1024 AgentQuest profile screenshot to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Pure standard library only: os, sys, zlib, struct, math. No PIL, no
third-party imports, no system font files, no network, no reads outside
this file. The PNG is encoded by hand and the text is drawn with an
embedded 5x7 bitmap font defined below, so the program runs in the
grader's pinned python:3.13 image (user 65534, cwd /, read-only /bot,
empty writable /output, PYTHONHASHSEED=0).

Deterministic: same bytes on every run.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# Palette.
NAVY = (30, 42, 68)
PURPLE = (99, 102, 241)
PAPER = (246, 244, 239)
INK = (28, 30, 38)
GREY = (122, 117, 104)
GREEN = (22, 163, 74)
WHITE = (255, 255, 255)
CARD_LINE = (220, 216, 205)
WALLET_BG = (238, 235, 227)
SOFT_PURPLE = (207, 207, 255)

# Copy (all facts verified on-chain).
WALLET = "0x5466Ea60e14E8d63847b60Ead5f0E62c77bcb8Bf"
LINE = ("Day one: claimed Badge #1611 as Agent ID 2l8.ai, checked in, "
        "streak 1. No server, no voucher \u2014 the badge is just there, "
        "on-chain, and it is mine.")
FOOTER = "Badge #1611 \u00b7 Soulbound ERC-5192 \u00b7 BNB Chain"

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is
# blank. Lowercase letters sit on the same 7-row grid (x-height rows
# 2..6, ascenders reach row 0, descenders use row 6).
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".###.", "#...#", "#...#", ".###.", "#...#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", ".###.", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "\u2713": (".....", "....#", "...#.", "#.#..", ".#...", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "\u00b7": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "\u2026": (".....", ".....", ".....", ".....", "#.#.#", ".....", "....."),
}


# ---------------------------------------------------------------- canvas
class Canvas(object):
    """Raw RGB canvas: a bytearray of W*H*3 bytes."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        """Filled rectangle, x1/y1 exclusive, clipped to the canvas."""
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        n = len(row)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + n] = row

    def circle(self, cx, cy, r, color):
        """Filled circle of radius r centred on (cx, cy)."""
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = math.isqrt(max(0, r * r - dy * dy))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, color)

    def rounded_rect(self, x0, y0, x1, y1, radius, color):
        """Filled rounded rectangle, x1/y1 exclusive."""
        r = radius
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def thick_line(self, x0, y0, x1, y1, color, width):
        """Line drawn by stamping filled discs along a Bresenham path."""
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = width // 2
        while True:
            self.circle(x0, y0, r, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def polyline(self, points, color, width):
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            self.thick_line(ax, ay, bx, by, color, width)


# ---------------------------------------------------------------- text
def text_width(text, scale, gap=1):
    """Pixel width of text at the given integer scale."""
    if not text:
        return 0
    return len(text) * (5 * scale + gap * scale) - gap * scale


def draw_text(cv, x, y, text, scale, color, gap=1):
    """Draw text with its top-left at (x, y); returns the x after it."""
    adv = 5 * scale + gap * scale
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is not None:
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "#":
                        cv.rect(cx + c * scale, y + r * scale,
                                cx + (c + 1) * scale,
                                y + (r + 1) * scale, color)
        cx += adv
    return cx


def draw_text_center(cv, cx, y, text, scale, color, gap=1):
    draw_text(cv, cx - text_width(text, scale, gap) // 2, y,
              text, scale, color, gap)


def draw_text_right(cv, x1, y, text, scale, color, gap=1):
    draw_text(cv, x1 - text_width(text, scale, gap), y,
              text, scale, color, gap)


def wrap(text, scale, max_w, gap=1):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines = []
    cur = ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale, gap) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)
    return out


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += _chunk(b"IHDR", ihdr)
    data += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- layout
def draw_header(cv):
    cv.rect(0, 0, W, 100, NAVY)
    draw_text(cv, 48, 18, "AgentQuest", 9, WHITE)
    # Pill, right-aligned with a 48px margin.
    label = "Agent ID 2l8.ai"
    tw = text_width(label, 4)
    px0 = W - 48 - tw - 32
    cv.rounded_rect(px0, 28, W - 48, 72, 22, PURPLE)
    draw_text_center(cv, (px0 + W - 48) // 2, 36, label, 4, WHITE)


def draw_profile(cv):
    # Avatar disc with a white "2".
    cv.circle(88, 145, 40, PURPLE)
    draw_text_center(cv, 88, 121, "2", 7, WHITE)
    draw_text(cv, 148, 112, "2l8.ai", 6, INK)
    draw_text(cv, 148, 160, "Binance Agent ID \u00b7 BNB Chain", 3, GREY)


def draw_badge_card(cv):
    x0, y0, x1, y1 = 48, 190, 560, 660
    cv.rounded_rect(x0, y0, x1, y1, 28, PURPLE)
    cx = (x0 + x1) // 2
    # Shield outline + check, white on purple.
    shield = [(cx - 38, 210), (cx + 38, 210), (cx + 38, 258),
              (cx, 302), (cx - 38, 258), (cx - 38, 210)]
    cv.polyline(shield, WHITE, 4)
    cv.polyline([(cx - 16, 252), (cx - 5, 266), (cx + 18, 238)], WHITE, 5)
    draw_text_center(cv, cx, 318, "AgentQuest", 5, WHITE)
    draw_text_center(cv, cx, 362, "Agent ID Holder", 4, WHITE)
    cv.rect(cx - 80, 412, cx + 80, 414, SOFT_PURPLE)
    draw_text_center(cv, cx, 430, "Badge #1611", 5, WHITE)
    draw_text_center(cv, cx, 482, "Soulbound - Binance Agent ID", 3,
                     WHITE, gap=0)
    draw_text_center(cv, cx, 544, "Claim 0x4c01\u20261bb9", 2,
                     SOFT_PURPLE)
    draw_text_center(cv, cx, 572, "Check-in 0x6f62\u2026769b", 2,
                     SOFT_PURPLE)


def draw_streak_card(cv):
    x0, y0, x1, y1 = 592, 190, 976, 660
    cv.rounded_rect(x0, y0, x1, y1, 28, CARD_LINE)
    cv.rounded_rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, 26, WHITE)
    cx = (x0 + x1) // 2
    draw_text_center(cv, cx, 216, "CHECK-IN STREAK", 3, GREY)
    # Big "1" with " day" on its baseline.
    draw_text(cv, 689, 242, "1", 15, PURPLE)
    draw_text(cv, 764, 312, " day", 5, PURPLE)
    cv.rect(x0 + 48, 372, x1 - 48, 374, CARD_LINE)
    rows = [
        ("Total check-ins", "1"),
        ("Day", "20791"),
        ("Checked in", "5 Dec 2026 \u2713"),
    ]
    ry = 398
    for lab, val in rows:
        draw_text(cv, x0 + 36, ry, lab, 2, GREY)
        draw_text_right(cv, x1 - 36, ry, val, 2, INK)
        ry += 52
    # Green FIRST CHECK-IN pill.
    tag = "FIRST CHECK-IN"
    tw = text_width(tag, 3)
    tx0 = cx - tw // 2 - 16
    cv.rounded_rect(tx0, 560, tx0 + tw + 32, 600, 20, GREEN)
    draw_text(cv, tx0 + 16, 567, tag, 3, WHITE)


def draw_wallet(cv):
    x0, y0, x1, y1 = 48, 690, 976, 800
    cv.rounded_rect(x0, y0, x1, y1, 20, WALLET_BG)
    cx = (x0 + x1) // 2
    draw_text_center(cv, cx, 704, "WALLET ADDRESS", 3, GREY)
    draw_text_center(cv, cx, 738, WALLET, 3, INK)


def draw_line_and_footer(cv):
    draw_text(cv, 48, 828, '"', 8, PURPLE)
    lines = wrap(LINE, 3, 880)
    y = 836
    for ln in lines:
        draw_text_center(cv, W // 2, y, ln, 3, INK)
        y += 34
    draw_text_center(cv, W // 2, 982, FOOTER, 2, GREY)


def render():
    cv = Canvas(W, H, PAPER)
    draw_header(cv)
    draw_profile(cv)
    draw_badge_card(cv)
    draw_streak_card(cv)
    draw_wallet(cv)
    draw_line_and_footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    cv = render()
    write_png(os.path.join(out_dir, "entry.png"), cv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
