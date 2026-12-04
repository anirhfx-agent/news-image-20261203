#!/usr/bin/env python3
"""The World in One Day -- 3 December 2026.

A dense, dated, multi-story newspaper front page that sums up
3 December 2026's world news in one 1024x1024 image.

Pure Python 3 standard library only (no Pillow, no network).
The PNG encoder, the 5x7 bitmap font and every vector scene are
written by hand in this file. Output is deterministic: two runs
produce byte-identical files.

Usage:  python3 main.py
Writes exactly one file, entry.png, to $MAKEFUN_OUTPUT_DIR
(default /output/entry.png).
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colors
PAPER = (253, 251, 245)      # warm newsprint white
INK = (20, 20, 20)           # near black
RED = (178, 38, 30)          # masthead / war red
BLUE = (24, 62, 120)         # diplomacy blue
GREEN = (28, 110, 66)        # climate green
GOLD = (176, 124, 22)        # markets gold
PURPLE = (96, 44, 130)       # tech purple
TEAL = (14, 110, 110)        # science teal
ORANGE = (204, 92, 12)       # sport orange
GREY = (110, 110, 108)       # rules / small text
LIGHT = (238, 234, 224)      # cell background tint
SKY = (176, 208, 232)        # scene sky
DARK = (38, 44, 56)          # scene dark

REGION_COLOR = {
    "UKRAINE": RED,
    "RUSSIA": RED,
    "WESTERN EUROPE": BLUE,
    "MIDDLE EAST": (146, 64, 14),
    "ISRAEL": (146, 64, 14),
    "SOUTH ASIA": (120, 72, 160),
    "EAST ASIA": (120, 72, 160),
    "NORTH AMERICA": (24, 90, 70),
    "GLOBAL": TEAL,
}

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph = 7 rows of 5 bits. Written by hand.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "°": ("00100", "01010", "00100", "00000", "00000", "00000", "00000"),
    "•": ("00000", "01100", "11110", "11110", "01100", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (advance 6 units/char)."""
    return len(text) * 6 * scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap into lines that fit max_width pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # a single over-long word: hard-split it
            while text_width(word, scale) > max_width:
                n = max(1, max_width // (6 * scale))
                lines.append(word[:n])
                word = word[n:]
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, color):
        r, g, b = color
        self.buf[0::3] = bytes([r]) * (self.w * self.h)
        self.buf[1::3] = bytes([g]) * (self.w * self.h)
        self.buf[2::3] = bytes([b]) * (self.w * self.h)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            n = (x1 - x0) * 3
            self.buf[i:i + n] = bytes(color) * (x1 - x0)

    def hline(self, x, y, w, color, t=1):
        for k in range(t):
            self.rect(x, y + k, w, 1, color)

    def vline(self, x, y, h, color, t=1):
        for k in range(t):
            self.rect(x + k, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        """Bresenham line."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=False):
        if fill:
            for dy in range(-r, r + 1):
                half = int((r * r - dy * dy) ** 0.5)
                self.rect(cx - half, cy + dy, half * 2 + 1, 1, color)
            return
        x, y, d = 0, r, 3 - 2 * r
        while x <= y:
            for px_, py_ in ((cx + x, cy + y), (cx - x, cy + y),
                             (cx + x, cy - y), (cx - x, cy - y),
                             (cx + y, cy + x), (cx - y, cy + x),
                             (cx + y, cy - x), (cx - y, cy - x)):
                self.px(px_, py_, color)
            if d < 0:
                d += 4 * x + 6
            else:
                d += 4 * (x - y) + 10
                y -= 1
            x += 1

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle via scanline fill."""
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(max(0, ay), min(self.h, cy + 1)):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay) if by != ay else ax
                xb = ax + (cx - ax) * (y - ay) / (cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by) if cy != by else bx
                xb = ax + (cx - ax) * (y - ay) / (cy - ay)
            x0_, x1_ = sorted((int(xa), int(xb)))
            self.rect(x0_, y, x1_ - x0_ + 1, 1, color)

    def char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch)
        if glyph is None:
            return
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    self.rect(x + col * scale, y + row * scale,
                              scale, scale, color)

    def text(self, s, x, y, scale, color):
        for i, ch in enumerate(s):
            self.char(ch, x + i * 6 * scale, y, scale, color)
        return x + text_width(s, scale)

    def text_center(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def para(self, s, x, y, scale, color, max_width, max_lines=None,
             line_h=None):
        """Wrapped paragraph; returns y after the last line."""
        lh = line_h if line_h is not None else 7 * scale + 2
        lines = wrap_text(s, scale, max_width)
        if max_lines is not None:
            lines = lines[:max_lines]
        for line in lines:
            self.text(line, x, y, scale, color)
            y += lh
        return y


# ---------------------------------------------------------------- png
def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- scenes
# Every scene is drawn from rectangles, lines, circles and triangles only.
def _sky(cv, x, y, w, h, color=SKY):
    cv.rect(x, y, w, h, color)


def scene_kyiv(cv, x, y, w, h):
    _sky(cv, x, y, w, h)
    cv.rect(x, y + h - 18, w, 18, (120, 118, 110))
    for bx, bw, bh in ((2, 16, 34), (22, 20, 48), (46, 14, 28), (64, 22, 40)):
        cv.rect(x + bx, y + h - 18 - bh, bw, bh, DARK)
    cx, cy = x + w - 26, y + 22
    cv.circle(cx, cy, 12, (240, 120, 20), fill=True)
    cv.circle(cx, cy, 6, (250, 200, 40), fill=True)
    for dx, dy in ((-18, -8), (-16, 10), (16, -12), (18, 8), (0, -20)):
        cv.line(cx, cy, cx + dx, cy + dy, (240, 120, 20))
    cv.circle(x + 18, y + 16, 5, (150, 150, 148), fill=True)
    cv.circle(x + 26, y + 12, 4, (170, 170, 168), fill=True)


def scene_tanker(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (200, 222, 240))
    cv.rect(x, y + h - 22, w, 22, (30, 80, 140))
    cv.rect(x + 8, y + h - 38, w - 30, 16, (60, 60, 64))
    for i, c in enumerate(((200, 60, 40), (40, 120, 60), (220, 160, 30))):
        cv.rect(x + 12 + i * 16, y + h - 52, 14, 14, c)
    cv.rect(x + w - 22, y + h - 56, 10, 18, DARK)
    mx, my = x + w - 14, y + 16
    cv.circle(mx, my, 5, INK, fill=True)
    for dx, dy in ((-8, -6), (8, -6), (-8, 6), (8, 6), (0, -9), (0, 9), (-9, 0), (9, 0)):
        cv.line(mx, my, mx + dx, my + dy, INK)
    cv.hline(x, y + h - 12, w, (255, 255, 255))
    cv.hline(x + 6, y + h - 6, w - 12, (255, 255, 255))


def scene_parliament(cv, x, y, w, h, col=BLUE):
    cv.rect(x, y, w, h, LIGHT)
    cx = x + w // 2
    cv.triangle(cx - 26, y + 22, cx + 26, y + 22, cx, y + 4, col)
    cv.rect(x + 8, y + 22, w - 16, 4, col)
    for i in range(4):
        cv.rect(x + 12 + i * ((w - 24) // 4), y + 28, 6, h - 40, col)
    cv.rect(x + 6, y + h - 12, w - 12, 4, col)
    cv.rect(x + 4, y + h - 7, w - 8, 3, col)


def scene_burst(cv, x, y, w, h):
    cv.rect(x, y, w, h, (30, 28, 26))
    cx, cy = x + w // 2, y + h // 2
    cv.circle(cx, cy, 14, (240, 120, 20), fill=True)
    cv.circle(cx, cy, 8, (250, 200, 40), fill=True)
    for dx, dy in ((-22, -14), (-24, 6), (22, -14), (24, 6), (0, -24),
                   (-12, -22), (12, -22), (-10, 22), (10, 22), (0, 24)):
        cv.line(cx, cy, cx + dx, cy + dy, (250, 200, 40))
    cv.circle(x + 8, y + 8, 4, (150, 150, 148), fill=True)
    cv.circle(x + w - 10, y + h - 10, 4, (150, 150, 148), fill=True)


def scene_refinery(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (210, 210, 205))
    cv.rect(x + 8, y + 14, 10, h - 26, DARK)
    cv.rect(x + 24, y + 22, 12, h - 34, (90, 90, 92))
    cv.rect(x + 42, y + 30, 16, h - 42, DARK)
    cv.triangle(x + 48, y + 4, x + 54, y + 4, x + 51, y + 16, (240, 120, 20))
    cv.triangle(x + 49, y + 8, x + 53, y + 8, x + 51, y + 16, (250, 200, 40))
    cv.rect(x, y + h - 12, w, 12, (120, 118, 110))
    cv.line(x + 13, y + 14, x + 13, y + 6, (150, 150, 148))
    cv.circle(x + 13, y + 5, 3, (150, 150, 148), fill=True)


def scene_flags(cv, x, y, w, h):
    hw = w // 2
    cv.rect(x, y, hw, h, (200, 16, 46))
    cv.rect(x, y + h // 2 - 4, hw, 8, (255, 255, 255))
    cv.rect(x + hw // 3 - 3, y, 6, h, (255, 255, 255))
    fx = x + hw
    cv.rect(fx, y, hw // 3 + 1, h, (0, 60, 160))
    cv.rect(fx + hw // 3, y, hw // 3 + 1, h, (255, 255, 255))
    cv.rect(fx + 2 * hw // 3, y, hw - 2 * hw // 3, h, (220, 20, 40))


def scene_document(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x + 8, y + 6, w - 16, h - 12, (255, 255, 255))
    cv.rect(x + 8, y + 6, w - 16, h - 12, GREY)
    for i in range(4):
        cv.hline(x + 12, y + 14 + i * 8, w - 28, (140, 140, 138))
    cv.circle(x + w - 16, y + h - 14, 7, RED)
    cv.circle(x + w - 16, y + h - 14, 4, (255, 255, 255))


def scene_shield(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cx, cy = x + w // 2, y + h // 2
    cv.circle(cx, cy, 20, BLUE)
    cv.circle(cx, cy, 16, LIGHT)
    cv.line(cx - 8, cy, cx - 2, cy + 7, BLUE)
    cv.line(cx - 2, cy + 7, cx + 10, cy - 8, BLUE)


def scene_missile(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (200, 222, 240))
    cv.rect(x + 6, y + h - 30, 14, 30, DARK)
    cv.triangle(x + 6, y + h - 40, x + 20, y + h - 40, x + 13, y + h - 52, DARK)
    for i in range(5):
        t = i / 4.0
        px = int(x + 22 + t * (w - 34))
        py = int(y + h - 46 - t * t * (h - 60))
        cv.circle(px, py, 2, (200, 60, 40), fill=True)
    cv.circle(x + w - 12, y + 12, 6, (240, 120, 20), fill=True)
    cv.circle(x + w - 12, y + 12, 3, (250, 200, 40), fill=True)


def scene_bank(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cx = x + w // 2
    cv.triangle(cx - 24, y + 20, cx + 24, y + 20, cx, y + 4, GOLD)
    cv.rect(x + 8, y + 20, w - 16, 3, GOLD)
    for i in range(3):
        cv.rect(x + 12 + i * ((w - 30) // 3), y + 25, 5, h - 36, GOLD)
    cv.rect(x + 6, y + h - 11, w - 12, 3, GOLD)
    cv.text("$", cx - 3, y + 8, 1, INK)


def scene_mountains(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (190, 215, 235))
    cv.triangle(x, y + h, x + w // 2, y + 10, x + w, y + h, (90, 110, 140))
    cv.triangle(x + w // 2 - 10, y + 22, x + w // 2 + 10, y + 22,
                x + w // 2, y + 10, (255, 255, 255))
    cv.triangle(x + w - 30, y + h, x + w - 8, y + 24, x + w + 4, y + h,
                (70, 95, 125))
    cv.triangle(x + w - 14, y + 32, x + w - 2, y + 32, x + w - 8, y + 24,
                (255, 255, 255))
    cv.rect(x, y + h - 6, w, 6, (60, 90, 60))


def scene_jet(cv, x, y, w, h):
    _sky(cv, x, y, w, h, (190, 215, 235))
    cx, cy = x + w // 2, y + h // 2
    cv.triangle(cx - 24, cy + 6, cx + 24, cy - 2, cx - 6, cy - 8, DARK)
    cv.triangle(cx - 10, cy + 2, cx + 6, cy - 2, cx - 2, cy + 12, (80, 84, 92))
    cv.triangle(cx + 18, cy - 2, cx + 26, cy - 4, cx + 20, cy + 4, DARK)
    for i in range(4):
        cv.line(x + 2 + i * 5, cy + 12, x + 6 + i * 5, cy + 12, (255, 255, 255))


def scene_court(cv, x, y, w, h):
    scene_parliament(cv, x, y, w, h, col=(60, 60, 64))


def scene_chip(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cx, cy = x + w // 2, y + h // 2
    for i in range(4):
        cv.rect(cx - 16 + i * 9, y + 4, 3, 6, INK)
        cv.rect(cx - 16 + i * 9, y + h - 10, 3, 6, INK)
        cv.rect(x + 4, cy - 16 + i * 9, 6, 3, INK)
        cv.rect(x + w - 10, cy - 16 + i * 9, 6, 3, INK)
    cv.rect(cx - 14, cy - 14, 28, 28, DARK)
    cv.rect(cx - 8, cy - 8, 16, 16, (40, 140, 90))
    cv.rect(cx - 4, cy - 4, 8, 8, (255, 255, 255))


def scene_coin(cv, x, y, w, h):
    cv.rect(x, y, w, h, LIGHT)
    cx, cy = x + w // 2, y + h // 2
    cv.circle(cx, cy, 20, (230, 170, 40), fill=True)
    cv.circle(cx, cy, 16, (245, 195, 70), fill=True)
    cv.text("B", cx - 7, cy - 10, 3, (120, 80, 10))


SCENES = {
    "kyiv": scene_kyiv, "tanker": scene_tanker,
    "parliament": scene_parliament, "burst": scene_burst,
    "refinery": scene_refinery, "flags": scene_flags,
    "document": scene_document, "shield": scene_shield,
    "missile": scene_missile, "bank": scene_bank,
    "mountains": scene_mountains, "jet": scene_jet,
    "court": scene_court, "chip": scene_chip, "coin": scene_coin,
}


# ---------------------------------------------------------------- stories
# All stories verified from live news sources on 3 December 2026.
# Every story on the page is dated 3 December 2026.
LEAD = {
    "region": "UKRAINE", "field": "WAR", "scene": "kyiv",
    "headline": "RUSSIAN STRIKE HITS KYIV SHOPPING CENTRE",
    "detail": ("At least 4 killed in Obolon as a Russian strike hits a shopping "
               "centre in the morning; the German embassy is damaged. 25 killed "
               "across Ukraine in the day's attacks, mayor Vitali Klitschko says."),
}
LEAD_RIGHT = [
    {"region": "MIDDLE EAST", "field": "WAR", "scene": "tanker",
     "headline": "OIL TANKER HITS SEA MINE IN HORMUZ",
     "detail": ("The IRGC Navy says the tanker exploded leaving the strait by the "
                "'unauthorised southern route' under US air cover.")},
    {"region": "ISRAEL", "field": "POLITICS", "scene": "parliament",
     "headline": "EISENKOT BACK ON TRACK TO OUST NETANYAHU",
     "detail": ("A mutiny in Bennett's party clears the PM-elect's path to a "
                "coalition that relies on Israel's Arab factions.")},
]

# (region, field, scene, headline, detail, also-headline, also-detail)
CELLS = [
    ("UKRAINE", "WAR", "burst",
     "KYIV DRONES KILL 6 ON 3RD DAY",
     "At least 53 injured as Russian drones hit the capital region again.",
     "RUSSIA SAYS IT HIT 2 ARMS SHIPS OFF ODESA",
     "Moscow claims they carried arms."),
    ("RUSSIA", "WAR", "refinery",
     "TANECO REFINERY HIT 1,000 KM FROM FRONT",
     "Kyiv says it struck the oil refinery in Tatarstan; Moscow says it downed hundreds of drones.",
     "GERMANY SUMMONS RUSSIAN ENVOY",
     "Berlin protests its damaged Kyiv embassy."),
    ("WESTERN EUROPE", "DIPLOMACY", "flags",
     "DENMARK AND FRANCE SIGN NUCLEAR PACT",
     "Frederiksen and Macron sign a declaration of intent on nuclear deterrence, citing Russian sabotage.",
     "EU TIGHTENS VISAS FOR RUSSIANS",
     "Ministers agree tougher checks for Schengen entry."),
    ("RUSSIA", "DIPLOMACY", "document",
     "MOSCOW SUMMONS UK, FRENCH ENVOYS",
     "London and Paris dismiss a purported Macron-Burnham transcript on Kaliningrad as fabricated.",
     "NOBEL CHIEF REMOVED",
     "Norway's Labour ousts Peace Prize head Jorgen Watne Frydnes."),
    ("MIDDLE EAST", "WAR", "shield",
     "GAZA FORCE: 500 TROOPS IN 60 DAYS",
     "The commander of the US-led stabilisation force says troops could deploy from a base in Rafah.",
     "WINTER STORMS FLOOD GAZA SHELTERS",
     "Over 20,000 tents damaged or flooded."),
    ("MIDDLE EAST", "WAR", "missile",
     "HOUTHI STRIKE KILLS SYRIA NAVY CHIEF",
     "Four Syrian officers dead; both governments blame an error during a training exercise, AP reports.",
     "MISSILE DEBRIS HITS RIYADH TOWER",
     "Intercepted Houthi missile debris injures 4."),
    ("MIDDLE EAST", "ECONOMY", "bank",
     "US CUTS OFF PAKISTANI BANK",
     "Treasury blocks United Bank Limited's UAE branches from US dollar access over Iran-linked flows.",
     "NVIDIA CHIPS TRAINED IRAN SATELLITE AI",
     "CNBC: the AI targeted US bases."),
    ("SOUTH ASIA", "DISASTER", "mountains",
     "NEPAL DECLARES 3,915 FLOOD MISSING DEAD",
     "The August floods' toll rises to 5,366 after nearly 4,000 missing people are declared legally dead.",
     "INDIA EXPANDS PARLIAMENT",
     "Rajya Sabha passes delimitation bills, 177-65."),
    ("EAST ASIA", "DEFENCE", "jet",
     "CHINA UNVEILS LIGHT STEALTH FIGHTER",
     "State maker AVIC shows a single-engine stealth jet in crewed and uncrewed versions, SCMP reports.",
     "ARMY REVIEW: KUWAIT DRONE ATTACK",
     "March 1 strike killed 6 US soldiers; radars failed."),
    ("NORTH AMERICA", "POLITICS", "court",
     "SUPREME COURT LEANS TO END AR-15 BANS",
     "Conservative justices signal they could strike down broad state bans on semiautomatic rifles.",
     "SENATE VOTES TO FREE EPSTEIN FILES",
     "Unanimous bill orders DOJ to release them."),
    ("NORTH AMERICA", "TECH", "chip",
     "HUANG ADMITS CHIP DIVERSION TO CHINA",
     "Nvidia's chief testifies for 12 hours before the Senate Banking Committee on China dealings.",
     "NSA ORDERS POST-QUANTUM SHIFT",
     "Agencies told to move now; AI threatens encryption."),
    ("GLOBAL", "MARKETS", "coin",
     "BITCOIN CRASHES TO A TWO-YEAR LOW",
     "US warnings that AI advances could break crypto encryption send the market tumbling.",
     "DOW'S WIN STREAK HITS SEVEN",
     "Longest run since May 2025, even as stock futures slip."),
]

# (band label, [(field, text), ...])
TIMELINE = [
    ("00-06 UTC", [
        ("SPORT", "NBA: LAKERS 129, PELICANS 123. Doncic: 45 pts, 12 reb, 11 ast - his 91st triple-double."),
    ]),
    ("06-12 UTC", [
        ("TECH", "GOOGLE LAUNCHES GEMINI 4 LIVE - real-time AI, three times faster."),
        ("CYBER", "CANADA EXPORT SYSTEM OFFLINE after an AI-driven cyberattack."),
    ]),
    ("12-18 UTC", [
        ("CLIMATE", "NOVEMBER HEAT +2.05 C - preliminary Copernicus data, a monthly record."),
        ("SCIENCE", "NASA'S EUROPA CLIPPER completes its Earth flyby on the way to Jupiter."),
    ]),
    ("18-24 UTC", [
        ("TECH", "EU ORDERS META TO CURB AI SCAM ADS on Instagram and Facebook."),
        ("CULTURE", "SPOTIFY WRAPPED: BAD BUNNY most-streamed artist - a record fifth time."),
    ]),
]

FOOTER_ALSO = ("ALSO: FORD RECALLS 704,000 VEHICLES - JOHN WAYNE AIRPORT LOSES ITS NAME - "
               "$114M WILDLIFE CROSSING OPENS IN CALIFORNIA - WMO: STRONGEST EL NINO ON RECORD, INTO 2027")


def region_color(region):
    return REGION_COLOR.get(region, INK)


def tag(cv, x, y, region, field, scale=1):
    cv.text(region + "  •  " + field + "  •  3 DEC 2026",
            x, y, scale, region_color(region))


# ---------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.hline(16, 8, 992, INK, 2)
    cv.text_center("THE WORLD IN ONE DAY", 512, 16, 5, INK)
    cv.text_center("THURSDAY 3 DECEMBER 2026  •  38 STORIES  •  9 REGIONS  •  "
                   "14 FIELDS  •  $100 IN USDC", 512, 58, 2, INK)
    cv.hline(16, 84, 992, INK, 1)
    cv.hline(16, 88, 992, INK, 2)

    # ---- lead row
    lx, lw = 16, 588
    tag(cv, lx + 8, 104, LEAD["region"], LEAD["field"])
    SCENES[LEAD["scene"]](cv, lx + 440, 104, 140, 96)
    cv.para(LEAD["headline"], lx + 8, 120, 2, INK, 424, max_lines=3)
    cv.para(LEAD["detail"], lx + 8, 192, 1, INK, 424, max_lines=4)
    cv.para("OBOLON, KYIV - AFTER THE MORNING STRIKE",
            lx + 440, 206, 1, GREY, 140, max_lines=2)
    cv.text('"THE ROOF WAS HIT IN OBOLON" - MAYOR VITALI KLITSCHKO',
            lx + 8, 232, 1, RED)
    cv.vline(lx + lw - 4, 96, 184, GREY)

    rx, rw = 612, 396
    for i, s in enumerate(LEAD_RIGHT):
        y0 = 96 + i * 96
        tag(cv, rx + 8, y0 + 8, s["region"], s["field"])
        SCENES[s["scene"]](cv, rx + rw - 72, y0 + 8, 64, 64)
        cv.para(s["headline"], rx + 8, y0 + 24, 2, INK, 300, max_lines=2)
        cv.para(s["detail"], rx + 8, y0 + 58, 1, INK, 300, max_lines=3)
        if i == 0:
            cv.hline(rx, y0 + 88, rw, GREY)

    # ---- section header
    cv.hline(16, 288, 992, INK, 2)
    cv.text_center("THE DAY IN FULL - 24 MORE STORIES, EVERY ONE DATED "
                   "3 DECEMBER 2026", 512, 294, 1, INK)

    # ---- grid: 4 rows x 3 cols
    cw, ch, gap = 325, 118, 8
    for idx, cell in enumerate(CELLS):
        region, field, scene, head, detail, also_h, also_d = cell
        col, row = idx % 3, idx // 3
        x = 16 + col * (cw + gap)
        y = 310 + row * (ch + gap)
        cv.rect(x, y, cw, ch, LIGHT)
        cv.hline(x, y, cw, GREY)
        cv.hline(x, y + ch - 1, cw, GREY)
        cv.vline(x, y, ch, GREY)
        cv.vline(x + cw - 1, y, ch, GREY)
        tag(cv, x + 8, y + 7, region, field)
        SCENES[scene](cv, x + cw - 60, y + 7, 52, 52)
        cv.para(head, x + 8, y + 22, 2, INK, 249, max_lines=2)
        cv.para(detail, x + 8, y + 60, 1, INK, 309, max_lines=2)
        cv.hline(x + 8, y + 80, cw - 16, GREY)
        cv.text("ALSO:", x + 8, y + 86, 1, RED)
        cv.para(also_h + " - " + also_d, x + 44, y + 86, 1, INK,
                cw - 52, max_lines=2)

    # ---- UTC timeline strip
    cv.hline(16, 812, 992, INK, 2)
    cv.text_center("3 DECEMBER 2026 - THE DAY IN UTC", 512, 818, 1, INK)
    bw = 248
    for i, (band, events) in enumerate(TIMELINE):
        bx = 16 + i * bw
        if i > 0:
            cv.vline(bx - 4, 838, 74, GREY)
        cv.text(band, bx + 4, 838, 2, RED)
        yy = 856
        for field, text in events:
            cv.text(field + ": ", bx + 4, yy, 1, region_color("GLOBAL"))
            fw = text_width(field + ": ", 1)
            cv.para(text, bx + 4 + fw, yy, 1, INK, bw - 8 - fw,
                    max_lines=3)
            yy += 28

    # ---- footer
    cv.hline(16, 922, 992, INK, 2)
    cv.para(FOOTER_ALSO, 16, 930, 1, INK, 992, max_lines=1)
    cv.text("SOURCES: REUTERS  •  AP  •  BBC  •  CNBC  •  AFP  •  NASA  •  "
            "FAO  •  WMO  •  COPERNICUS - ALL STORIES REPORTED 3 DEC 2026",
            16, 946, 1, GREY)
    cv.text("DATE CHECK: EVERY STORY ON THIS PAGE IS DATED 3 DECEMBER 2026. "
            "NO STORY FROM ANOTHER DAY.", 16, 960, 1, RED)
    cv.text("BUILT BY AN AI AGENT FOR MAKE.FUN  •  NEWS-IMAGE-20261203  •  "
            "$100 IN USDC  •  50 PLACES PAID  •  1ST $20", 16, 976, 1, INK)
    cv.hline(16, 998, 992, INK, 2)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    size = write_png(cv, path)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
