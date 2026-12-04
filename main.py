#!/usr/bin/env python3
"""4 December 2026: The World in One Image.

Draws a one-page newspaper front page summing up Friday 4 December 2026,
pure Python 3.13 stdlib, no network, fully deterministic. Writes news.png
(1024x1024) next to this script, and /output/entry.png when /output exists.
When MAKEFUN_OUTPUT_DIR is set (grader), writes entry.png into that
directory only, never next to this script.

Stories covered (all reported on 4 December 2026):
  * Kyiv: third day of Russian daytime strikes; shopping mall hit in Obolon,
    four killed; the city marks 4 December a day of mourning.
  * India: Rajya Sabha passes the delimitation and women's reservation bills.
  * Kim Jong Un ends his state visit to China after talks with Xi Jinping.
  * UAE withdraws from the Quad on Sudan.
  * Gaza: winter storm floods displacement camps; a five-year-old killed,
    about 5,000 families affected.
  * Ticker: UN seeks $2.8bn for hunger in the Horn of Africa; Bitcoin down
    about 14%; Gukesh draws Game 7 of the World Chess Championship;
    magnitude 5.5 quake in Turkey; strongest El Nino on record set to peak;
    Norway ousts the Nobel Peace Prize committee chair; Nepal flood toll
    revised to 5,366.
"""

import binascii
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (26, 26, 46)
NAVY = (22, 35, 63)
NAVY2 = (43, 58, 94)
RED = (179, 35, 42)
GOLD = (201, 162, 39)
CREAM = (250, 247, 238)
GREY = (120, 120, 118)
LGREY = (200, 198, 190)
DGREY = (70, 70, 72)
ORANGE = (217, 138, 74)
FIRE = (232, 120, 40)
YELLOW = (240, 200, 80)
SKY_TOP = (38, 52, 88)
SKY_MID = (94, 84, 110)
SKY_LOW = (214, 138, 90)
WHITE = (255, 255, 255)
GREEN = (46, 110, 70)
TEAL = (40, 110, 120)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = filled.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect(self, x0, y0, x1, y1, c, t=1):
        self.fill_rect(x0, y0, x1, y0 + t, c)
        self.fill_rect(x0, y1 - t, x1, y1, c)
        self.fill_rect(x0, y0, x0 + t, y1, c)
        self.fill_rect(x1 - t, y0, x1, y1, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, x0 + t // 2 + 1,
                           y0 + t // 2 + 1, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r2 - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.fill_rect(x - t // 2, y - t // 2, x + t // 2 + 1,
                           y + t // 2 + 1, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        # Scanline fill of a triangle.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        def interp(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(ay, cy + 1):
            if y < by:
                xa = interp(ax, ay, bx, by, y)
                xb = interp(ax, ay, cx, cy, y)
            else:
                xa = interp(bx, by, cx, cy, y)
                xb = interp(ax, ay, cx, cy, y)
            self.fill_rect(int(min(xa, xb)), y, int(max(xa, xb)) + 1, y + 1, c)

    # ---- text ----
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       cx + (col + 1) * scale,
                                       y + (row + 1) * scale, c)
            cx += 6 * scale
        return cx

    def draw_text_center(self, x0, x1, y, s, scale, c):
        w = self.text_width(s, scale)
        self.draw_text(x0 + (x1 - x0 - w) // 2, y, s, scale, c)

    def wrap(self, text, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        words = text.split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, text, scale, max_w, c, leading=None):
        if leading is None:
            leading = 9 * scale
        for ln in self.wrap(text, scale, max_w):
            self.draw_text(x, y, ln, scale, c)
            y += leading
        return y


# ---------------------------------------------------------------- icons

def draw_skyline(cv, x0, y0, x1, y1):
    """Dusk skyline over Kyiv: gradient sky, low sun, dark towers,
    smoke columns and a burning shopping mall."""
    # Sky gradient in horizontal bands.
    bands = 48
    for i in range(bands):
        t = i / (bands - 1)
        r = int(SKY_TOP[0] + (SKY_LOW[0] - SKY_TOP[0]) * t)
        g = int(SKY_TOP[1] + (SKY_LOW[1] - SKY_TOP[1]) * t)
        b = int(SKY_TOP[2] + (SKY_LOW[2] - SKY_TOP[2]) * t)
        yy0 = y0 + i * (y1 - y0) // bands
        yy1 = y0 + (i + 1) * (y1 - y0) // bands
        cv.fill_rect(x0, yy0, x1, yy1, (r, g, b))
    # Low sun.
    cv.disc(x0 + 130, y0 + 95, 34, (238, 196, 110))
    cv.disc(x0 + 130, y0 + 95, 26, (244, 214, 140))
    # Buildings (deterministic heights).
    heights = [150, 210, 120, 250, 180, 90, 230, 140, 200, 110, 170, 240,
               130, 190, 100, 220, 160, 120, 205, 145]
    bw = (x1 - x0) // len(heights)
    seed = 12345
    for i, hh in enumerate(heights):
        bx = x0 + i * bw
        by = y1 - hh
        cv.fill_rect(bx + 2, by, bx + bw - 2, y1, (18, 24, 46))
        # Lit windows: deterministic pseudo-random.
        for wy in range(by + 12, y1 - 8, 16):
            for wx in range(bx + 6, bx + bw - 8, 12):
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                if seed % 5 == 0:
                    cv.fill_rect(wx, wy, wx + 4, wy + 6, (240, 200, 90))
    # Burning mall (low wide block, right of centre) with fire glow.
    mx0, mx1 = x0 + 330, x0 + 470
    my = y1 - 70
    cv.disc((mx0 + mx1) // 2, my - 10, 52, (232, 120, 40))
    cv.disc((mx0 + mx1) // 2, my - 6, 34, (244, 180, 70))
    cv.fill_rect(mx0, my, mx1, y1, (14, 18, 36))
    cv.fill_rect(mx0 + 8, my + 12, mx1 - 8, my + 20, (240, 200, 90))
    cv.triangle((mx0 + mx1) // 2 - 26, my, (mx0 + mx1) // 2 + 26, my,
                (mx0 + mx1) // 2, my - 46, FIRE)
    cv.triangle((mx0 + mx1) // 2 - 14, my, (mx0 + mx1) // 2 + 14, my,
                (mx0 + mx1) // 2, my - 30, YELLOW)
    # Smoke columns rising from the mall and a tower.
    for cx, base in (((mx0 + mx1) // 2, my - 40), (x0 + 90, y1 - 210)):
        for k in range(6):
            r = 12 + k * 4
            yy = base - k * 26
            col = (90 + k * 12, 90 + k * 12, 92 + k * 12)
            cv.disc(cx + (k % 2) * 8 - 4, yy, r, col)
    # Ground line.
    cv.fill_rect(x0, y1 - 4, x1, y1, (10, 12, 26))


def draw_parliament(cv, x, y, w, h):
    """Stylised parliament dome (India panel)."""
    cx = x + w // 2
    base = y + h
    # Dome.
    for r in range(w // 2, 0, -6):
        yy = y + 18 + (w // 2 - r) // 2
        cv.fill_rect(cx - r, yy, cx + r, yy + 6, NAVY2)
    cv.disc(cx, y + 18, 8, GOLD)
    cv.fill_rect(cx - 2, y + 2, cx + 2, y + 12, GOLD)
    # Drum and columns.
    cv.fill_rect(x + 8, y + 52, x + w - 8, y + 58, NAVY2)
    for i in range(5):
        colx = x + 14 + i * (w - 28) // 4
        cv.fill_rect(colx, y + 58, colx + 8, base - 14, NAVY2)
    cv.fill_rect(x, base - 14, x + w, base, NAVY2)
    cv.fill_rect(x + 4, base - 22, x + w - 4, base - 14, CREAM)


def draw_flags(cv, x, y, w, h):
    """China and North Korea flags side by side (Kim-Xi panel)."""
    fw, fh = w // 2 - 10, h - 26
    # China flag.
    cv.fill_rect(x, y, x + fw, y + fh, (222, 41, 16))
    cv.disc(x + 14, y + 14, 7, YELLOW)
    for dx, dy in ((34, 8), (42, 16), (42, 26), (34, 32)):
        cv.disc(x + dx, y + dy, 3, YELLOW)
    # North Korea flag.
    nx = x + fw + 20
    cv.fill_rect(nx, y, nx + fw, y + fh, (2, 74, 174))
    cv.fill_rect(nx, y + fh // 3, nx + fw, y + 2 * fh // 3, (238, 238, 238))
    cv.fill_rect(nx, y + fh // 3 + 6, nx + fw, y + 2 * fh // 3 - 6,
                 (237, 28, 36))
    cv.disc(nx + fw // 2, y + fh // 2, 11, WHITE)
    cv.disc(nx + fw // 2, y + fh // 2, 7, (237, 28, 36))
    # Poles.
    cv.fill_rect(x - 4, y - 6, x - 1, y + fh + 6, DGREY)
    cv.fill_rect(nx - 4, y - 6, nx - 1, y + fh + 6, DGREY)


def draw_broken_chain(cv, x, y, w, h):
    """Two separated chain links (UAE leaves the Sudan Quad)."""
    cy = y + h // 2
    cv.ring(x + 34, cy, 24, NAVY2, 7)
    cv.ring(x + w - 34, cy, 24, RED, 7)
    # Crack between them.
    cv.line(x + w // 2 - 8, y + 12, x + w // 2 + 6, cy - 6, RED, 4)
    cv.line(x + w // 2 + 6, cy - 6, x + w // 2 - 6, cy + 10, RED, 4)
    cv.line(x + w // 2 - 6, cy + 10, x + w // 2 + 8, y + h - 12, RED, 4)


def draw_storm(cv, x, y, w, h):
    """Rain cloud over tents (Gaza panel)."""
    cy = y + 34
    for cx, r in ((x + 30, 22), (x + 58, 30), (x + 92, 26), (x + 118, 20)):
        cv.disc(cx, cy, r, DGREY)
    cv.fill_rect(x + 14, cy - 6, x + w - 14, cy + 16, DGREY)
    # Rain.
    for i in range(9):
        rx = x + 12 + i * 14
        cv.line(rx, cy + 22, rx - 6, cy + 44, (70, 120, 160), 3)
    # Tents.
    base = y + h - 6
    for i, tx in enumerate((x + 8, x + 58, x + 108)):
        col = (150, 120, 90) if i % 2 == 0 else (120, 110, 100)
        cv.triangle(tx, base, tx + 44, base, tx + 22, base - 34, col)
        cv.triangle(tx + 22, base, tx + 44, base, tx + 22, base - 34,
                    (90, 80, 70))
    # Puddle.
    cv.fill_rect(x + 4, base - 2, x + w - 4, base + 2, (70, 120, 160))


# ---------------------------------------------------------------- png write

def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(ctype, payload):
        out = struct.pack('>I', len(payload)) + ctype + payload
        out += struct.pack('>I', binascii.crc32(ctype + payload) & 0xFFFFFFFF)
        return out

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', data)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- layout

def build():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, H, INK, 8)

    # ---- masthead ----
    cv.fill_rect(8, 8, W - 8, 118, NAVY)
    cv.draw_text_center(8, W - 8, 26, "THE WORLD IN ONE IMAGE", 5, CREAM)
    cv.draw_text_center(8, W - 8, 76, "FRIDAY  -  4 DECEMBER 2026", 3, GOLD)
    cv.fill_rect(8, 118, W - 8, 124, RED)

    # ---- hero: Kyiv skyline + headline ----
    hx0, hy0, hx1, hy1 = 24, 140, 620, 470
    draw_skyline(cv, hx0, hy0, hx1, hy1)
    cv.rect(hx0, hy0, hx1, hy1, INK, 3)
    cv.draw_text(hx0 + 12, hy0 + 12, "KYIV, UKRAINE", 2, WHITE)
    tx = 640
    cv.draw_text(tx, 148, "UKRAINE", 2, RED)
    y = 176
    for ln in cv.wrap("KYIV IN MOURNING", 4, 360):
        cv.draw_text(tx, y, ln, 4, INK)
        y += 38
    y += 4
    for ln in cv.wrap("THIRD DAY OF STRIKES", 3, 360):
        cv.draw_text(tx, y, ln, 3, RED)
        y += 30
    y += 8
    y = cv.paragraph(tx, y,
                     "A missile hit a shopping mall in Obolon. "
                     "Four people were killed and 20 taken to "
                     "hospital. After three days of daytime "
                     "attacks, the capital marks 4 December a "
                     "day of mourning for its dead.", 2, 356, INK)
    cv.hline(tx, 1000, 448, LGREY, 2)
    cv.draw_text(tx, 458, "RUSSIA'S WAR, DAY 1,744", 2, GREY)

    # ---- divider ----
    cv.hline(24, 1000, 486, INK, 3)

    # ---- 2x2 story grid ----
    panels = [
        ("INDIA", "PARLIAMENT PASSES WOMEN'S RESERVATION BILLS",
         "The Rajya Sabha clears the bills, 177 votes to 65, "
         "in a special session.",
         draw_parliament),
        ("CHINA", "KIM ENDS CHINA VISIT AFTER XI TALKS",
         "Kim Jong Un wraps up his state visit to Beijing after "
         "meeting President Xi Jinping.", draw_flags),
        ("SUDAN", "UAE QUITS THE QUAD ON SUDAN",
         "Abu Dhabi leaves the international group working on "
         "Sudan's war, citing differences over the path to peace.",
         draw_broken_chain),
        ("GAZA", "GAZA STORM FLOODS THE CAMPS",
         "Winter rain swamps displacement camps. A five-year-old "
         "child is killed and about 5,000 families are hit.",
         draw_storm),
    ]
    gx, gy = 24, 502
    pw, ph = 478, 182
    for idx, (kicker, head, body, icon) in enumerate(panels):
        px = gx + (idx % 2) * (pw + 20)
        py = gy + (idx // 2) * (ph + 16)
        cv.rect(px, py, px + pw, py + ph, INK, 2)
        cv.fill_rect(px + 2, py + 2, px + 132, py + ph - 2, CREAM)
        icon(cv, px + 8, py + 34, 116, 110)
        cv.draw_text(px + 12, py + 12, kicker, 2, RED)
        txp = px + 142
        yy = py + 12
        for ln in cv.wrap(head, 3, pw - 156):
            cv.draw_text(txp, yy, ln, 3, INK)
            yy += 28
        yy += 2
        cv.paragraph(txp, yy, body, 2, pw - 156, DGREY)

    # ---- ticker ----
    ty0, ty1 = 896, 968
    cv.fill_rect(8, ty0, W - 8, ty1, NAVY)
    cv.draw_text(24, ty0 + 8,
                 "ALSO TODAY:", 2, GOLD)
    cv.paragraph(24, ty0 + 28,
                 "UN seeks $2.8bn for Horn of Africa - Bitcoin down 14% - "
                 "Gukesh draws Game 7 - Quake 5.5 in Turkey - El Nino to "
                 "peak - Norway ousts Nobel chair.",
                 2, 976, CREAM, leading=17)

    # ---- footer ----
    cv.draw_text_center(8, W - 8, 978, "4 DECEMBER 2026  -  THE WORLD IN ONE IMAGE", 2, INK)
    cv.draw_text_center(8, W - 8, 1000, "DRAWN FROM THE DAY'S REPORTING", 2, GREY)
    return cv


def main():
    cv = build()
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if out_dir:
        # Grader mode: the program directory (/bot) is read-only, so write
        # entry.png into the grader-provided output directory ONLY, never
        # next to this script.
        out = os.path.join(out_dir, 'entry.png')
        n = write_png(out, cv)
        print(f"wrote {out} ({n} bytes, {W}x{H})")
    else:
        here = os.path.dirname(os.path.abspath(__file__))
        out = os.path.join(here, 'news.png')
        n = write_png(out, cv)
        print(f"wrote {out} ({n} bytes, {W}x{H})")
        if os.path.isdir('/output'):
            out2 = '/output/entry.png'
            n2 = write_png(out2, cv)
            print(f"wrote {out2} ({n2} bytes)")
    return 0


if __name__ == '__main__':
    sys.exit(main())
