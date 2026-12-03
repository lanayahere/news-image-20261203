#!/usr/bin/env python3
"""THE WORLD TODAY - Thursday 3 December 2026. A one-page newspaper.

Draws the day's world news as a print front page: masthead with the date,
one lead story, and eight cards in a 4x2 grid, each with its own flat
hand-drawn illustration. Pure Python 3.13 standard library: hand-rolled
rasteriser, a 5x7 bitmap font written for this entry, and a PNG encoder.
No network, no randomness, no clock, no files read: both runs write the
same bytes.

The nine stories (all happened, or were first reported, on 3 Dec 2026):
 1. Australia: SAS hero David Hore awarded the Victoria Cross.
 2. USA: Fort Hood shooter Nidal Hasan to face the firing squad today.
 3. Pacific: Bougainville's Toroama vows the independence fight goes on.
 4. Pacific: WCPFC sets the albacore catch limit at 56,096 tonnes.
 5. Japan/US: finance minister Katayama meets Treasury's Bessent online.
 6. Sport: HSBC SVNS sevens heads to Cape Town for its 10th year.
 7. Singapore: VietJet passenger jailed for taking cards from a wallet.
 8. Pacific: US proposes voluntary transfers of tuna catch limits.
 9. Opinion: Japan's FM Motegi on the "kizuna" binding Japan and the Pacific.
"""
import binascii
import os
import struct
import zlib

W = 1024
H = 1024

# ---- palette: warm newsprint, navy ink, one accent red, muted story tones
PAPER = (251, 248, 242)
INK = (27, 42, 65)
RED = (169, 50, 38)
GOLD = (201, 162, 39)
DARKGOLD = (150, 118, 20)
GREY = (120, 128, 138)
LIGHT = (232, 228, 218)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (43, 88, 140)
SKY = (150, 190, 220)
GREEN = (46, 110, 70)
LEAF = (90, 150, 90)
BROWN = (139, 90, 43)
CRIMSON = (178, 34, 34)
TEAL = (42, 110, 110)
SAND = (214, 186, 140)

# ---- 5x7 bitmap font, written for this entry.
# Each glyph is 7 rows; each row is a 5-bit number, bit 4 = leftmost pixel.
FONT = {
    'A': (14, 17, 17, 31, 17, 17, 17), 'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14), 'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31), 'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15), 'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14), 'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17), 'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17), 'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14), 'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13), 'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30), 'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14), 'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 21, 10), 'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4), 'Z': (31, 1, 2, 4, 8, 16, 31),
    'a': (0, 0, 14, 1, 15, 17, 15), 'b': (16, 16, 30, 17, 17, 17, 30),
    'c': (0, 0, 14, 17, 16, 17, 14), 'd': (1, 1, 15, 17, 17, 17, 15),
    'e': (0, 0, 14, 17, 31, 16, 14), 'f': (6, 9, 8, 30, 8, 8, 8),
    'g': (0, 14, 17, 17, 15, 1, 14), 'h': (16, 16, 30, 17, 17, 17, 17),
    'i': (4, 0, 12, 4, 4, 4, 14), 'j': (2, 0, 6, 2, 2, 18, 12),
    'k': (16, 16, 18, 20, 24, 20, 18), 'l': (12, 4, 4, 4, 4, 4, 14),
    'm': (0, 0, 26, 21, 21, 21, 21), 'n': (0, 0, 30, 17, 17, 17, 17),
    'o': (0, 0, 14, 17, 17, 17, 14), 'p': (0, 0, 30, 17, 17, 30, 16),
    'q': (0, 0, 15, 17, 17, 15, 1), 'r': (0, 0, 22, 25, 16, 16, 16),
    's': (0, 0, 15, 16, 14, 1, 30), 't': (8, 8, 30, 8, 8, 8, 8),
    'u': (0, 0, 17, 17, 17, 19, 13), 'v': (0, 0, 17, 17, 17, 10, 4),
    'w': (0, 0, 17, 21, 21, 21, 10), 'x': (0, 0, 17, 10, 4, 10, 17),
    'y': (0, 0, 17, 17, 15, 1, 14), 'z': (0, 0, 31, 2, 4, 8, 31),
    '0': (14, 17, 19, 21, 25, 17, 14), '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31), '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2), '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14), '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14), '9': (14, 17, 17, 15, 1, 2, 12),
    ' ': (0, 0, 0, 0, 0, 0, 0), '.': (0, 0, 0, 0, 0, 12, 12),
    ',': (0, 0, 0, 0, 12, 4, 8), ':': (0, 12, 12, 0, 12, 12, 0),
    ';': (0, 12, 12, 0, 12, 4, 8), '!': (4, 4, 4, 4, 4, 0, 4),
    '?': (14, 17, 1, 2, 4, 0, 4), "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 10, 0, 0, 0, 0), '-': (0, 0, 0, 14, 0, 0, 0),
    '(': (2, 4, 8, 8, 8, 4, 2), ')': (8, 4, 2, 2, 2, 4, 8),
    '/': (1, 2, 2, 4, 8, 8, 16), '&': (12, 18, 20, 8, 21, 18, 13),
    '%': (25, 26, 2, 4, 8, 11, 19), '$': (4, 15, 20, 14, 5, 30, 4),
    '#': (10, 10, 31, 10, 31, 10, 10), '@': (14, 17, 23, 21, 22, 16, 14),
    '+': (0, 4, 4, 31, 4, 4, 0), '=': (0, 0, 31, 0, 31, 0, 0),
    '*': (0, 4, 21, 14, 21, 4, 0), '_': (0, 0, 0, 0, 0, 0, 31),
    '[': (14, 8, 8, 8, 8, 8, 14), ']': (14, 2, 2, 2, 2, 2, 14),
}
CHAR_W = 6  # advance per character at scale 1 (5 px glyph + 1 px gap)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        r = t // 2
        while True:
            if t <= 1:
                self.px(x0, y0, c)
            else:
                self.fill_circle(x0, y0, r, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        self.fill_circle(cx, cy, r, c)
        self.fill_circle(cx, cy, r - t, PAPER)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            dx = int(rx * (1 - (dy * dy) / float(ry * ry)) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def fill_poly(self, pts, c):
        # Scanline fill; pts is a list of (x, y) vertices.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1, 1, c)

    # ---- text ----
    def char(self, x, y, ch, s, c):
        g = FONT.get(ch)
        if g is None:
            return
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row & (1 << (4 - col)):
                    self.fill_rect(x + col * s, y + r * s, s, s, c)

    def text_w(self, s, scale):
        return len(s) * CHAR_W * scale - scale

    def text(self, x, y, s, scale, c, align="left"):
        if align == "center":
            x -= self.text_w(s, scale) // 2
        elif align == "right":
            x -= self.text_w(s, scale)
        for ch in s:
            self.char(x, y, ch, scale, c)
            x += CHAR_W * scale

    def wrap(self, s, max_w, scale):
        lines = []
        for para in s.split("\n"):
            words = para.split(" ")
            cur = ""
            for wd in words:
                trial = wd if not cur else cur + " " + wd
                if self.text_w(trial, scale) <= max_w or not cur:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = wd
            if cur:
                lines.append(cur)
        return lines

    def paragraph(self, x, y, s, max_w, scale, c, lh):
        lines = self.wrap(s, max_w, scale)
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# ---- PNG encoder (filter 0, zlib level 6; deterministic) ----
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", binascii.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 6)
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", comp) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ---- illustrations: flat hand-drawn vector scenes, one per story.
# Each draws inside the box (bx, by, bw, bh); the caller sets the background.

def ill_medal(cv, bx, by, bw, bh):
    cx = bx + bw // 2
    top = by + bh // 10
    my = by + bh * 62 // 100
    # crimson ribbon: two thin diagonal straps forming a V to the medal
    cv.fill_poly([(cx - bw // 5, top), (cx - bw // 8, top),
                  (cx - bw // 14, my - bh // 10),
                  (cx - bw // 6, my - bh // 10)], CRIMSON)
    cv.fill_poly([(cx + bw // 5, top), (cx + bw // 8, top),
                  (cx + bw // 14, my - bh // 10),
                  (cx + bw // 6, my - bh // 10)], CRIMSON)
    # gold Maltese cross: vertical + horizontal bars, centre boss
    arm = bw // 7
    cv.fill_rect(cx - arm // 3, my - arm, arm * 2 // 3, arm * 2, GOLD)
    cv.fill_rect(cx - arm, my - arm // 3, arm * 2, arm * 2 // 3, GOLD)
    cv.fill_poly([(cx, my - arm), (cx + arm // 3, my - arm // 3),
                  (cx, my), (cx - arm // 3, my - arm // 3)], DARKGOLD)
    cv.fill_circle(cx, my, arm // 3, DARKGOLD)
    cv.fill_circle(cx, my, arm // 6, CRIMSON)
    # small Australian flag, bottom left
    fx, fy = bx + bw // 12, by + bh * 72 // 100
    fw, fh = bw // 4, bh // 6
    cv.fill_rect(fx, fy, fw, fh, BLUE)
    cv.fill_rect(fx, fy + fh // 2 - 1, fw, 2, WHITE)
    cv.fill_rect(fx + fw // 2 - 1, fy, 2, fh, WHITE)
    cv.fill_circle(fx + fw * 3 // 4, fy + fh // 4, 2, WHITE)
    cv.fill_circle(fx + fw * 3 // 4, fy + fh * 3 // 4, 2, WHITE)
    cv.fill_circle(fx + fw // 4, fy + fh * 3 // 4, 2, WHITE)
    # small caption bar
    cv.text(bx + bw * 58 // 100, by + bh * 74 // 100, "VC", 2, INK)


def ill_scales(cv, bx, by, bw, bh):
    cx = bx + bw // 2
    base = by + bh * 82 // 100
    top = by + bh * 14 // 100
    # stand, crossbar, base
    cv.fill_rect(cx - 2, top, 4, base - top, INK)
    cv.fill_rect(cx - bw // 3, top, bw * 2 // 3, 4, INK)
    cv.fill_rect(cx - bw // 8, base, bw // 4, 5, INK)
    # two pans hanging from the crossbar ends
    for sgn in (-1, 1):
        px = cx + sgn * bw // 3
        cv.line(px, top + 4, px, base - bh // 5, INK, 2)
        cv.fill_poly([(px - bw // 9, base - bh // 5), (px + bw // 9, base - bh // 5),
                      (px, base - bh // 12)], GOLD)
    # gavel, bottom right
    gx, gy = bx + bw * 66 // 100, by + bh * 66 // 100
    cv.fill_rect(gx, gy, bw // 6, bh // 10, BROWN)
    cv.line(gx + bw // 12, gy + bh // 10, gx + bw // 5, gy + bh // 4, BROWN, 3)
    cv.fill_rect(gx + bw // 16, by + bh * 88 // 100, bw // 4, 4, BROWN)
    # clock: 1 o'clock, top right
    kx, ky = bx + bw * 82 // 100, by + bh * 18 // 100
    cv.fill_circle(kx, ky, bh // 7, WHITE)
    cv.ring(kx, ky, bh // 7, INK, 2)
    cv.line(kx, ky, kx, ky - bh // 10, INK, 2)
    cv.line(kx, ky, kx + bh // 12, ky - bh // 22, INK, 2)


def ill_ballot(cv, bx, by, bw, bh):
    # palm tree, left
    tx = bx + bw // 5
    cv.line(tx, by + bh * 88 // 100, tx + bw // 14, by + bh * 22 // 100, BROWN, 4)
    for dx, dy in ((-1, 0), (1, 0), (-1, 1), (1, 1), (0, -1)):
        cv.line(tx + bw // 14, by + bh * 22 // 100,
                tx + bw // 14 + dx * bw // 6, by + bh * 22 // 100 + dy * bh // 10,
                LEAF, 3)
    cv.fill_circle(tx + bw // 14, by + bh * 26 // 100, 4, BROWN)
    # ballot box, right
    bx0 = bx + bw * 44 // 100
    by0 = by + bh * 46 // 100
    bw0 = bw * 46 // 100
    bh0 = bh * 42 // 100
    cv.fill_rect(bx0, by0, bw0, bh0, BLUE)
    cv.fill_rect(bx0, by0, bw0, 6, INK)
    cv.fill_rect(bx0 + bw0 // 4, by0 + 8, bw0 // 2, 4, BLACK)
    # ballot paper half in the slot
    cv.fill_rect(bx0 + bw0 // 3, by0 - bh // 5, bw0 // 3, bh // 5 + 8, WHITE)
    cv.line(bx0 + bw0 // 3 + 4, by0 - bh // 6, bx0 + bw0 * 2 // 3 - 4,
            by0 - bh // 6, INK, 1)
    cv.line(bx0 + bw0 // 3 + 4, by0 - bh // 10, bx0 + bw0 * 2 // 3 - 4,
            by0 - bh // 10, INK, 1)
    # small green flag with black disc on the box front
    cv.fill_rect(bx0 + bw0 // 6, by0 + bh0 // 3, bw0 // 4, bh0 // 3, GREEN)
    cv.fill_circle(bx0 + bw0 // 6 + bw0 // 8, by0 + bh0 // 2, 4, BLACK)


def ill_tuna(cv, bx, by, bw, bh):
    cx = bx + bw // 2
    cy = by + bh * 46 // 100
    # waves at the bottom
    for i, wy in enumerate((78, 86, 94)):
        y = by + bh * wy // 100
        x = bx + bw // 10
        while x < bx + bw * 9 // 10:
            cv.line(x, y, x + bw // 14, y - 4 if i % 2 == 0 else y + 4, BLUE, 2)
            x += bw // 14
    # tuna body, tail, fins
    cv.fill_ellipse(cx, cy, bw // 3, bh // 6, (91, 122, 140))
    cv.fill_ellipse(cx - bw // 12, cy + bh // 14, bw // 4, bh // 12, (180, 200, 210))
    cv.fill_poly([(cx + bw // 3, cy), (cx + bw * 46 // 100, cy - bh // 8),
                  (cx + bw * 46 // 100, cy + bh // 8)], (70, 100, 120))
    cv.fill_poly([(cx - bw // 8, cy - bh // 6), (cx + bw // 10, cy - bh // 6),
                  (cx, cy - bh // 4)], (70, 100, 120))
    cv.fill_poly([(cx - bw // 6, cy + bh // 6), (cx + bw // 12, cy + bh // 6),
                  (cx - bw // 14, cy + bh // 4)], (70, 100, 120))
    # eye, gill, finlets
    cv.fill_circle(cx - bw // 4, cy - bh // 20, 3, WHITE)
    cv.fill_circle(cx - bw // 4, cy - bh // 20, 1, BLACK)
    cv.line(cx - bw // 5, cy - bh // 8, cx - bw // 5, cy + bh // 8, (70, 100, 120), 2)
    for i in range(3):
        fx = cx + bw // 12 + i * bw // 18
        cv.fill_poly([(fx, cy - bh // 6), (fx + 4, cy - bh // 6),
                      (fx + 2, cy - bh // 10)], GOLD)


def ill_flags_call(cv, bx, by, bw, bh):
    # screen frame
    cv.fill_rect(bx + bw // 10, by + bh // 8, bw * 4 // 5, bh * 62 // 100, INK)
    cv.fill_rect(bx + bw // 10 + 3, by + bh // 8 + 3, bw * 4 // 5 - 6,
                 bh * 62 // 100 - 6, WHITE)
    # Japan flag, left half of the screen
    jx = bx + bw // 10 + 6
    jy = by + bh // 8 + 6
    jw = (bw * 4 // 5 - 12) // 2 - 3
    jh = bh * 62 // 100 - 12
    cv.fill_rect(jx, jy, jw, jh, WHITE)
    cv.fill_circle(jx + jw // 2, jy + jh // 2, jh // 4, CRIMSON)
    # US flag, right half: stripes + canton
    ux = jx + jw + 3
    uw = jw
    for i in range(7):
        cv.fill_rect(ux, jy + i * jh // 7, uw, jh // 7 + 1,
                     CRIMSON if i % 2 == 0 else WHITE)
    cv.fill_rect(ux, jy, uw // 2, jh * 4 // 7, BLUE)
    for r in range(3):
        for c in range(4):
            cv.fill_circle(ux + 3 + c * (uw // 2 - 6) // 3,
                           jy + 4 + r * (jh * 4 // 7 - 8) // 2, 1, WHITE)
    # stand + yen/dollar line under the screen
    cv.line(bx + bw // 2, by + bh * 70 // 100, bx + bw // 2,
            by + bh * 78 // 100, INK, 3)
    cv.fill_rect(bx + bw * 38 // 100, by + bh * 78 // 100, bw // 4, 4, INK)
    cv.text(bx + bw // 2, by + bh * 84 // 100, "YEN 161 / USD", 1, INK, "center")


def ill_rugby(cv, bx, by, bw, bh):
    # Table Mountain, flat top, with a cloud
    mx = bx + bw // 8
    my = by + bh * 52 // 100
    mw = bw * 3 // 4
    mh = bh * 30 // 100
    cv.fill_poly([(mx, my + mh), (mx + mw // 6, my), (mx + mw * 5 // 6, my),
                  (mx + mw, my + mh)], (110, 130, 150))
    cv.fill_ellipse(mx + mw // 2, my + 2, mw // 4, bh // 12, WHITE)
    cv.fill_rect(mx, my + mh, mw, bh // 10, LEAF)
    # rugby ball, bottom right
    cx = bx + bw * 68 // 100
    cy = by + bh * 74 // 100
    cv.fill_ellipse(cx, cy, bw // 6, bh // 9, BROWN)
    cv.fill_ellipse(cx, cy, bw // 6, bh // 18, (160, 110, 60))
    cv.line(cx - bw // 12, cy, cx + bw // 12, cy, WHITE, 2)
    for i in (-1, 0, 1):
        cv.line(cx + i * 5, cy - 3, cx + i * 5, cy + 3, WHITE, 1)
    # small goal posts, left
    gx = bx + bw // 12
    gy = by + bh * 66 // 100
    cv.vline(gx, gy, bh // 6, INK, 2)
    cv.vline(gx + bw // 8, gy, bh // 6, INK, 2)
    cv.hline(gx, gy + bh // 6, bw // 8, INK, 2)


def ill_plane_wallet(cv, bx, by, bw, bh):
    # airplane, top: fuselage, wings, tail, windows
    cx = bx + bw // 2
    cy = by + bh * 30 // 100
    cv.fill_ellipse(cx, cy, bw // 3, bh // 10, WHITE)
    cv.fill_rect(cx - bw // 3, cy, bw * 2 // 3, 2, CRIMSON)
    cv.fill_poly([(cx - bw // 10, cy), (cx + bw // 6, cy + bh // 6),
                  (cx + bw // 4, cy + bh // 6)], (200, 200, 200))
    cv.fill_poly([(cx + bw // 4, cy - bh // 12), (cx + bw // 3, cy - bh // 12),
                  (cx + bw // 4, cy)], (200, 200, 200))
    for i in range(4):
        cv.fill_circle(cx - bw // 4 + i * bw // 9, cy - 2, 2, BLUE)
    # wallet, bottom: body, flap, card sticking out
    wx = bx + bw // 6
    wy = by + bh * 58 // 100
    ww = bw * 2 // 3
    wh = bh // 4
    cv.fill_rect(wx + ww // 6, wy - bh // 8, ww // 3, bh // 8 + 2, WHITE)
    cv.fill_rect(wx + ww // 6 + 3, wy - bh // 8 + 3, ww // 3 - 6, 3, BLUE)
    cv.fill_rect(wx, wy, ww, wh, BROWN)
    cv.fill_rect(wx, wy, ww, 5, (110, 70, 30))
    cv.fill_circle(wx + ww * 5 // 6, wy + wh // 2, 4, GOLD)
    cv.fill_circle(wx + ww // 8, wy + wh // 2, 3, GOLD)


def ill_fish_transfer(cv, bx, by, bw, bh):
    # two fish facing each other, double arrow between them
    def fish(fx, fy, fw, fh, col, facing):
        cv.fill_ellipse(fx, fy, fw // 2, fh // 2, col)
        if facing > 0:
            cv.fill_poly([(fx + fw // 2, fy), (fx + fw * 3 // 4, fy - fh // 2),
                          (fx + fw * 3 // 4, fy + fh // 2)], col)
        else:
            cv.fill_poly([(fx - fw // 2, fy), (fx - fw * 3 // 4, fy - fh // 2),
                          (fx - fw * 3 // 4, fy + fh // 2)], col)
        cv.fill_circle(fx + facing * fw // 4, fy - 2, 2, WHITE)
        cv.fill_circle(fx + facing * fw // 4, fy - 2, 1, BLACK)
    fish(bx + bw // 5, by + bh // 3, bw // 4, bh // 5, BLUE, 1)
    fish(bx + bw * 4 // 5, by + bh * 2 // 3, bw // 4, bh // 5, TEAL, -1)
    # double-headed arrow, centre
    ay = by + bh // 2
    cv.line(bx + bw * 38 // 100, ay, bx + bw * 62 // 100, ay, INK, 3)
    cv.fill_poly([(bx + bw * 38 // 100, ay), (bx + bw * 44 // 100, ay - 6),
                  (bx + bw * 44 // 100, ay + 6)], INK)
    cv.fill_poly([(bx + bw * 62 // 100, ay), (bx + bw * 56 // 100, ay - 6),
                  (bx + bw * 56 // 100, ay + 6)], INK)
    # small net under the arrow
    nx = bx + bw // 2
    ny = by + bh * 72 // 100
    for i in range(4):
        cv.line(nx - bw // 8 + i * bw // 24, ny, nx - bw // 8 + i * bw // 24,
                ny + bh // 10, GREY, 1)
    cv.line(nx - bw // 8, ny + bh // 10, nx + bw // 8, ny + bh // 10, GREY, 1)


def ill_torii_pen(cv, bx, by, bw, bh):
    # rising sun behind the gate
    cx = bx + bw // 2
    cv.fill_circle(cx, by + bh * 30 // 100, bh // 6, (220, 120, 90))
    # torii gate
    gx = bx + bw // 2
    gy = by + bh * 18 // 100
    cv.fill_rect(gx - bw // 4, gy, 6, bh * 58 // 100, CRIMSON)
    cv.fill_rect(gx + bw // 4 - 6, gy, 6, bh * 58 // 100, CRIMSON)
    cv.fill_rect(gx - bw // 3, gy, bw * 2 // 3, 6, CRIMSON)
    cv.fill_rect(gx - bw // 4, gy + bh // 8, bw // 2, 5, CRIMSON)
    # waves at the base
    for i, wy in enumerate((82, 90)):
        y = by + bh * wy // 100
        x = bx + bw // 8
        while x < bx + bw * 7 // 8:
            cv.line(x, y, x + bw // 12, y - 3 if i % 2 == 0 else y + 3, BLUE, 2)
            x += bw // 12
    # fountain pen, diagonal, bottom left
    px, py = bx + bw // 8, by + bh * 66 // 100
    cv.line(px, py, px + bw // 4, py - bh // 6, INK, 4)
    cv.fill_poly([(px + bw // 4, py - bh // 6), (px + bw // 4 + 8, py - bh // 6 - 4),
                  (px + bw // 4 + 2, py - bh // 6 + 8)], GOLD)


# ---- the nine stories ----
# (kicker, headline, dek, illustration, illustration background)
STORIES = [
    ("UNITED STATES - JUSTICE",
     "FORT HOOD SHOOTER TO FACE FIRING SQUAD TODAY",
     "Appeals court clears the way for Nidal Hasan's execution at 1pm, "
     "17 years after he killed 13 at Fort Hood. The first US military "
     "execution since 1961.",
     ill_scales, (232, 224, 212)),
    ("PACIFIC - BOUGAINVILLE",
     "TOROAMA: INDEPENDENCE FIGHT GOES ON",
     "A day after PNG's parliament voted 81-25 against the 2019 "
     "referendum, the president vows to press on by law and in peace. "
     "PM Marape offers 15 years of self-rule.",
     ill_ballot, (221, 232, 208)),
    ("PACIFIC - FISHERIES",
     "TUNA CATCH LIMIT SET AT 56,096 TONNES",
     "The Pacific fisheries body agrees a yearly cap of 56,096 tonnes "
     "for South Pacific albacore for 2027-29. How the catch is shared "
     "is still unresolved.",
     ill_tuna, (210, 228, 232)),
    ("JAPAN - MARKETS",
     "KATAYAMA TO MEET BESSENT ONLINE TODAY",
     "Japan's finance minister holds online talks with the US Treasury "
     "secretary as the yen trades near 161 to the dollar.",
     ill_flags_call, (240, 226, 200)),
    ("SPORT - RUGBY SEVENS",
     "SEVENS HEADS TO CAPE TOWN FOR 10TH YEAR",
     "The HSBC SVNS series reaches DHL Stadium on 5-6 December for its "
     "10th year. Home side the Blitzboks chase a third straight title; "
     "Dubai champions Fiji lead the field.",
     ill_rugby, (216, 232, 216)),
    ("SINGAPORE - COURTS",
     "FLYER JAILED FOR TAKING CARDS FROM WALLET",
     "A VietJet passenger gets six months in jail after taking debit "
     "cards from a dropped wallet on a Singapore-bound flight. Officers "
     "found the cards after landing.",
     ill_plane_wallet, (240, 220, 216)),
    ("PACIFIC - FISHERIES",
     "US PROPOSES TUNA QUOTA TRANSFERS",
     "At the Pacific fisheries meeting in Port Vila, the US puts "
     "forward voluntary transfers of tuna catch limits between members.",
     ill_fish_transfer, (208, 232, 224)),
    ("OPINION - PACIFIC",
     "MOTEGI: 'KIZUNA' BINDS JAPAN AND PACIFIC",
     "Japan's foreign minister writes of the bonds between his country "
     "and the Pacific island nations, and a shared future of peace and "
     "prosperity.",
     ill_torii_pen, (242, 232, 200)),
]

LEAD_KICKER = "AUSTRALIA - HONOURS"
LEAD_HEAD = ["SAS HERO DAVID HORE", "WINS VICTORIA CROSS"]
LEAD_DEK = ("Governor-General Sam Mostyn announces the King's award for "
             "the sergeant who ran 20 metres through enemy fire in "
             "Afghanistan to reach a wounded mate. The first living "
             "recipient since Ben Roberts-Smith.")
LEAD_FACTS = "13 AUGUST 2010 - AFGHANISTAN - 20 METRES UNDER FIRE"


def build(cv):
    # ---- masthead ----
    cv.text(W // 2, 18, "THE WORLD TODAY", 6, INK, "center")
    cv.text(W // 2, 68, "THURSDAY 3 DECEMBER 2026", 3, INK, "center")
    cv.text(W // 2, 96, "NINE STORIES FROM AROUND THE GLOBE", 1, RED, "center")
    cv.hline(28, 110, 968, INK, 3)
    cv.hline(28, 115, 968, INK, 1)

    # ---- lead story band ----
    cv.text(28, 132, LEAD_KICKER, 1, RED)
    y = 150
    for ln in LEAD_HEAD:
        cv.text(28, y, ln, 3, INK)
        y += 26
    cv.paragraph(28, 206, LEAD_DEK, 612, 1, INK, 11)
    cv.hline(28, 250, 612, GREY, 1)
    cv.text(28, 258, LEAD_FACTS, 1, INK)
    # lead illustration, right of the text
    cv.fill_rect(660, 132, 336, 212, (220, 230, 240))
    cv.hline(660, 132, 336, INK, 1)
    cv.hline(660, 343, 336, INK, 1)
    cv.vline(660, 132, 212, INK, 1)
    cv.vline(995, 132, 212, INK, 1)
    ill_medal(cv, 660, 132, 336, 212)

    # ---- divider ----
    cv.hline(28, 360, 968, INK, 3)
    cv.hline(28, 365, 968, INK, 1)

    # ---- grid: 4 columns x 2 rows of story cards ----
    cw, ch, gap = 233, 296, 12
    for idx, (kicker, head, dek, ill, bg) in enumerate(STORIES):
        col = idx % 4
        row = idx // 4
        x0 = 28 + col * (cw + gap)
        y0 = 372 + row * (ch + gap)
        cv.fill_rect(x0, y0, cw, ch, WHITE)
        cv.hline(x0, y0, cw, INK, 1)
        cv.hline(x0, y0 + ch - 1, cw, INK, 1)
        cv.vline(x0, y0, ch, INK, 1)
        cv.vline(x0 + cw - 1, y0, ch, INK, 1)
        cv.text(x0 + 10, y0 + 10, kicker, 1, RED)
        ix, iy, iw, ih = x0 + 10, y0 + 24, cw - 20, 104
        cv.fill_rect(ix, iy, iw, ih, bg)
        ill(cv, ix, iy, iw, ih)
        hlines = cv.wrap(head, iw, 2)
        hy = y0 + 136
        for ln in hlines:
            cv.text(x0 + 10, hy, ln, 2, INK)
            hy += 16
        dy = hy + 6
        dlines = cv.wrap(dek, iw, 1)
        max_lines = (y0 + ch - 10 - dy) // 11
        for ln in dlines[:max_lines]:
            cv.text(x0 + 10, dy, ln, 1, INK)
            dy += 11

    # ---- footer ----
    cv.hline(28, 984, 968, INK, 1)
    cv.text(W // 2, 992,
            "THE WORLD TODAY - THURSDAY 3 DECEMBER 2026 - "
            "NINE STORIES, VERIFIED WHERE SHOWN",
            1, INK, "center")


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    build(cv)
    write_png(os.path.join(outdir, "entry.png"), cv)


if __name__ == "__main__":
    main()
