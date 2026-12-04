#!/usr/bin/env python3
"""news-image-20261204 v1 — "Harbor Ledger".

Draws one 1024x1024 image summing up Friday 4 December 2026 world news.
Pure Python stdlib. Deterministic: two runs write byte-identical PNGs.
No network. Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
"""
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER   = (246, 241, 227)   # warm cream paper
CARD    = (255, 253, 246)   # card white
PANEL   = (237, 230, 210)   # pale panel
FOREST  = (35, 68, 52)      # deep forest green header
FOREST2 = (26, 51, 39)      # darker forest
ORANGE  = (200, 90, 46)     # burnt orange accent
GOLD    = (192, 138, 30)    # ochre gold
INK     = (34, 31, 26)      # near-black ink
MUTED   = (107, 98, 82)     # muted brown-grey
LINE    = (180, 168, 140)   # hairline
RED     = (166, 58, 42)     # badge red
WHITE   = (255, 255, 255)
CREAM   = (246, 241, 227)
SKY     = (176, 205, 214)   # pale sky blue for scenes
SEA     = (46, 110, 138)    # sea blue
SUN     = (224, 122, 48)    # sun orange
GRASS   = (94, 128, 74)     # muted green

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = on. Written from scratch for this entry.
FONT = {}
def _g(name, rows):
    FONT[name] = rows

_g('A', [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"])
_g('B', ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."])
_g('C', [".####", "#....", "#....", "#....", "#....", "#....", ".####"])
_g('D', ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."])
_g('E', ["#####", "#....", "#....", "####.", "#....", "#....", "#####"])
_g('F', ["#####", "#....", "#....", "####.", "#....", "#....", "#...."])
_g('G', [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."])
_g('H', ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"])
_g('I', [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('J', ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."])
_g('K', ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"])
_g('L', ["#....", "#....", "#....", "#....", "#....", "#....", "#####"])
_g('M', ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"])
_g('N', ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"])
_g('O', [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."])
_g('P', ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."])
_g('Q', [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"])
_g('R', ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"])
_g('S', [".####", "#....", "#....", ".###.", "....#", "....#", "####."])
_g('T', ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."])
_g('U', ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."])
_g('V', ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."])
_g('W', ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"])
_g('X', ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"])
_g('Y', ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."])
_g('Z', ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"])
_g('0', [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."])
_g('1', ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('2', [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"])
_g('3', ["####.", "....#", "....#", ".###.", "....#", "....#", "####."])
_g('4', ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."])
_g('5', ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."])
_g('6', [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."])
_g('7', ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."])
_g('8', [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."])
_g('9', [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."])
_g('a', [".....", ".....", ".####", "....#", ".####", "#...#", ".###."])
_g('b', ["#....", "#....", "####.", "#...#", "#...#", "#...#", "####."])
_g('c', [".....", ".....", ".####", "#....", "#....", "#....", ".####"])
_g('d', ["....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"])
_g('e', [".....", ".....", ".###.", "#...#", "#####", "#....", ".###."])
_g('f', ["..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."])
_g('g', [".....", ".####", "#...#", "#...#", ".####", "....#", ".###."])
_g('h', ["#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"])
_g('i', [".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."])
_g('j', ["...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."])
_g('k', ["#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."])
_g('l', [".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."])
_g('m', [".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"])
_g('n', [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"])
_g('o', [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."])
_g('p', [".....", ".....", "####.", "#...#", "#...#", "####.", "#...."])
_g('q', [".....", ".....", ".####", "#...#", "#...#", ".####", "....#"])
_g('r', [".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."])
_g('s', [".....", ".....", ".####", "#....", ".###.", "....#", "####."])
_g('t', [".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."])
_g('u', [".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."])
_g('v', [".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."])
_g('w', [".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."])
_g('x', [".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"])
_g('y', [".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."])
_g('z', [".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"])
_g(' ', [".....", ".....", ".....", ".....", ".....", ".....", "....."])
_g('.', [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."])
_g(',', [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."])
_g(':', [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."])
_g(';', [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."])
_g('!', ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."])
_g('?', [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."])
_g('-', [".....", ".....", ".....", ".####", ".....", ".....", "....."])
_g('(', ["...#.", "..#..", "..#..", "..#..", "..#..", "..#..", "...#."])
_g(')', [".#...", "..#..", "..#..", "..#..", "..#..", "..#..", ".#..."])
_g('/', ["....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."])
_g('%', ["##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"])
_g('+', [".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."])
_g('&', [".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"])
_g('*', [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."])
_g('#', [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."])
_g('=', [".....", ".....", ".###.", ".....", ".###.", ".....", "....."])
_g('<', ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."])
_g('>', [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."])
_g('_', [".....", ".....", ".....", ".....", ".....", ".....", "#####"])
_g('@', [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."])
_g('$', ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."])
_g('"', [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."])
_g('[', [".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."])
_g(']', [".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."])
_g("'", ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."])

# Fix glyphs that were accidentally given 8 rows above (keep exactly 7).
for _k in list(FONT):
    if len(FONT[_k]) > 7:
        FONT[_k] = FONT[_k][:7]
    assert len(FONT[_k]) == 7, _k
    for _r in FONT[_k]:
        assert len(_r) == 5, (_k, _r)


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines, each fitting max_w."""
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # hard-split a single over-long word
            while text_w(wd, scale) > max_w:
                n = max_w // char_w(scale)
                lines.append(wd[:n])
                wd = wd[n:]
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.buf = bytearray(PAPER[0] for _ in range(w * h * 3))
        # fill with paper colour
        for i in range(0, len(self.buf), 3):
            self.buf[i] = PAPER[0]
            self.buf[i + 1] = PAPER[1]
            self.buf[i + 2] = PAPER[2]
        self.clip = (0, 0, w, h)

    def set_clip(self, x, y, w, h):
        self.clip = (x, y, w, h)

    def clear_clip(self):
        self.clip = (0, 0, self.w, self.h)

    def px(self, x, y, c):
        cx, cy, cw, ch = self.clip
        if x < cx or y < cy or x >= cx + cw or y >= cy + ch:
            return
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        self.buf[i] = c[0]
        self.buf[i + 1] = c[1]
        self.buf[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, c)

    def rect(self, x, y, w, h, c):
        self.fill_rect(x, y, w, 1, c)
        self.fill_rect(x, y + h - 1, w, 1, c)
        self.fill_rect(x, y, 1, h, c)
        self.fill_rect(x + w - 1, y, 1, h, c)

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def ring(self, cx, cy, r, c):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.px(x, y, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    if y1 != y0:
                        xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(xs[j], xs[j + 1] + 1):
                    self.px(x, y, c)

    def text(self, x, y, s, scale, c):
        for ci, ch in enumerate(s):
            rows = FONT.get(ch)
            if rows is None:
                continue
            ox = x + ci * char_w(scale)
            for ry, row in enumerate(rows):
                for rx, bit in enumerate(row):
                    if bit == '#':
                        for dy in range(scale):
                            for dx in range(scale):
                                self.px(ox + rx * scale + dx, y + ry * scale + dy, c)

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def text_right(self, rx, y, s, scale, c):
        self.text(rx - text_w(s, scale), y, s, scale, c)


# ---------------------------------------------------------------- PNG encode
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scene art
# Every scene draws flat shapes inside its rect (x, y, w, h), clipped.
def scene_art(cv, key, x, y, w, h):
    cv.set_clip(x, y, w, h)
    cv.fill_rect(x, y, w, h, SKY if key not in ("chip", "jobs", "korea") else CARD)
    cx, cy = x + w // 2, y + h // 2
    if key == "mall":
        # Kyiv shopping mall: broken roof, smoke, rescue workers, cones
        cv.fill_rect(x, y + h - 26, w, 26, (120, 118, 108))
        cv.fill_rect(x + 8, y + h - 78, w - 16, 52, CARD)
        cv.fill_rect(x + 8, y + h - 78, w - 16, 8, FOREST)
        # broken roof slabs
        cv.poly([(x + 8, y + h - 78), (x + 60, y + h - 108), (x + 120, y + h - 84),
                 (x + 170, y + h - 104), (x + 230, y + h - 82), (x + w - 8, y + h - 78)],
                (70, 66, 60))
        cv.fill_rect(x + 30, y + h - 66, 26, 40, INK)
        cv.fill_rect(x + 70, y + h - 66, 26, 40, INK)
        cv.fill_rect(x + 150, y + h - 66, 26, 40, INK)
        cv.fill_rect(x + 190, y + h - 66, 26, 40, INK)
        # cracked glass (diagonal lines)
        cv.line(x + 30, y + h - 66, x + 56, y + h - 26, WHITE)
        cv.line(x + 56, y + h - 66, x + 30, y + h - 26, WHITE)
        cv.line(x + 190, y + h - 66, x + 216, y + h - 26, WHITE)
        # smoke plumes
        cv.circle(x + 70, y + 26, 16, (150, 148, 142))
        cv.circle(x + 96, y + 14, 20, (168, 166, 160))
        cv.circle(x + 128, y + 24, 14, (150, 148, 142))
        # sign
        cv.fill_rect(x + 96, y + h - 96, 74, 12, WHITE)
        cv.rect(x + 96, y + h - 96, 74, 12, INK)
        cv.text(x + 100, y + h - 94, "OASIS MALL", 1, INK)
        # rescue workers (simple figures)
        for fx in (x + 250, x + 286):
            cv.fill_rect(fx, y + h - 46, 8, 20, RED)
            cv.circle(fx + 4, y + h - 52, 5, (222, 184, 150))
            cv.fill_rect(fx + 1, y + h - 26, 3, 8, INK)
            cv.fill_rect(fx + 6, y + h - 26, 3, 8, INK)
        # cones + debris
        for fx in (x + 20, x + 120, x + 320):
            cv.poly([(fx, y + h - 18), (fx + 4, y + h - 30), (fx + 8, y + h - 18)], ORANGE)
        cv.fill_rect(x + 140, y + h - 22, 14, 4, (90, 86, 80))
        cv.fill_rect(x + 210, y + h - 20, 10, 3, (90, 86, 80))
    elif key == "elnino":
        # sun over wavy sea
        cv.circle(cx, y + h // 3, 22, SUN)
        for a in range(0, 360, 30):
            import math
            x0 = cx + int(30 * math.cos(math.radians(a)))
            y0 = y + h // 3 + int(30 * math.sin(math.radians(a)))
            x1 = cx + int(40 * math.cos(math.radians(a)))
            y1 = y + h // 3 + int(40 * math.sin(math.radians(a)))
            cv.line(x0, y0, x1, y1, SUN)
        for i, wy in enumerate((y + h - 34, y + h - 24, y + h - 14)):
            for xx in range(x + 6, x + w - 6, 14):
                cv.line(xx, wy, xx + 7, wy - 4, SEA)
                cv.line(xx + 7, wy - 4, xx + 14, wy, SEA)
        cv.fill_rect(x, y + h - 8, w, 8, SEA)
    elif key == "quake":
        # cracked buildings, one tilting
        cv.fill_rect(x, y + h - 14, w, 14, (120, 118, 108))
        cv.fill_rect(x + 14, y + 22, 34, h - 36, (96, 92, 86))
        cv.fill_rect(x + 58, y + 12, 34, h - 26, (70, 66, 60))
        cv.fill_rect(x + 102, y + 30, 34, h - 44, (120, 116, 108))
        # tilt the middle building top
        cv.poly([(x + 58, y + 12), (x + 92, y + 12), (x + 96, y + 4), (x + 62, y + 4)], (70, 66, 60))
        # windows
        for bx in (x + 20, x + 64, x + 108):
            for wy in (y + 30, y + 44):
                cv.fill_rect(bx, wy, 8, 8, GOLD)
        # ground crack zigzag
        cv.line(x + 10, y + h - 14, x + 40, y + h - 22, RED)
        cv.line(x + 40, y + h - 22, x + 70, y + h - 12, RED)
        cv.line(x + 70, y + h - 12, x + 100, y + h - 20, RED)
        cv.line(x + 100, y + h - 20, x + 130, y + h - 13, RED)
    elif key == "kim":
        # train + two flags
        cv.fill_rect(x, y + h - 20, w, 20, GRASS)
        cv.fill_rect(x + 20, y + 18, w - 40, 26, FOREST)
        cv.fill_rect(x + 20, y + 18, w - 40, 6, GOLD)
        for wx in range(x + 30, x + w - 30, 18):
            cv.fill_rect(wx, y + 28, 10, 8, GOLD)
        cv.circle(x + 34, y + h - 22, 5, INK)
        cv.circle(x + 60, y + h - 22, 5, INK)
        cv.circle(x + w - 34, y + h - 22, 5, INK)
        cv.circle(x + w - 60, y + h - 22, 5, INK)
        # flags on poles
        cv.vline(x + 12, y + 6, 22, INK)
        cv.fill_rect(x + 12, y + 6, 16, 10, RED)
        cv.vline(x + w - 28, y + 6, 22, INK)
        cv.fill_rect(x + w - 28, y + 6, 16, 10, (200, 40, 40))
    elif key == "nepal":
        # mountains + flood waves + house
        cv.poly([(x, y + h), (x + 30, y + 12), (x + 60, y + h)], (90, 96, 110))
        cv.poly([(x + 44, y + h), (x + 84, y + 4), (x + 124, y + h)], (70, 76, 92))
        cv.poly([(x + 20, y + 22), (x + 30, y + 12), (x + 40, y + 22)], WHITE)
        cv.poly([(x + 74, y + 16), (x + 84, y + 4), (x + 94, y + 16)], WHITE)
        for wy in (y + h - 22, y + h - 12):
            for xx in range(x + 4, x + w - 4, 16):
                cv.line(xx, wy, xx + 8, wy - 4, SEA)
                cv.line(xx + 8, wy - 4, xx + 16, wy, SEA)
        cv.fill_rect(x + 96, y + h - 40, 30, 20, (150, 90, 50))
        cv.poly([(x + 92, y + h - 40), (x + 111, y + h - 50), (x + 130, y + h - 40)], RED)
    elif key == "india":
        # parliament dome + tally bars, sized relative to h
        cv.fill_rect(x, y + h - 8, w, 8, (120, 118, 108))
        top = y + h // 2 - 4
        cv.fill_rect(x + 30, top + 8, w - 60, h - 8 - (top + 8 - y), CARD)
        cv.rect(x + 30, top + 8, w - 60, h - 8 - (top + 8 - y), INK)
        cv.circle(cx, top + 8, max(8, h // 5), GOLD)
        cv.fill_rect(cx - 2, top - 2, 4, 6, GOLD)
        for wx in range(x + 38, x + w - 38, 14):
            cv.fill_rect(wx, top + 14, 6, 8, INK)
        # tally: green bar long, red bar short
        cv.fill_rect(x + 12, y + 4, 70, 7, GRASS)
        cv.fill_rect(x + 12, y + 14, 26, 7, RED)
        cv.text(x + 86, y + 3, "177", 1, INK)
        cv.text(x + 42, y + 13, "65", 1, INK)
    elif key == "chip":
        # microchip + arrow east
        cv.fill_rect(cx - 18, cy - 18, 36, 36, INK)
        cv.fill_rect(cx - 11, cy - 11, 22, 22, GOLD)
        cv.fill_rect(cx - 5, cy - 5, 10, 10, INK)
        for px in range(cx - 18, cx + 19, 9):
            cv.vline(px, cy - 26, 8, INK)
            cv.vline(px, cy + 18, 8, INK)
            cv.hline(cx - 26, px, 8, INK)
            cv.hline(cx + 18, px, 8, INK)
        cv.line(cx + 26, cy, cx + 52, cy, RED)
        cv.poly([(cx + 52, cy), (cx + 42, cy - 6), (cx + 42, cy + 6)], RED)
    elif key == "boat":
        # crowded boat on waves
        for wy in (y + h - 18, y + h - 8):
            for xx in range(x + 4, x + w - 4, 16):
                cv.line(xx, wy, xx + 8, wy - 4, SEA)
                cv.line(xx + 8, wy - 4, xx + 16, wy, SEA)
        cv.poly([(x + 22, y + h - 34), (x + w - 22, y + h - 34),
                 (x + w - 34, y + h - 18), (x + 34, y + h - 18)], (120, 60, 40))
        for px in range(x + 34, x + w - 34, 12):
            cv.circle(px + 5, y + h - 40, 4, INK)
            cv.fill_rect(px + 1, y + h - 36, 8, 6, ORANGE if (px // 12) % 2 else RED)
    elif key == "gaza":
        # tent + rain + puddle
        cv.fill_rect(x, y + h - 12, w, 12, (120, 118, 108))
        cv.poly([(x + 30, y + h - 12), (x + 62, y + 22), (x + 94, y + h - 12)], (210, 198, 170))
        cv.poly([(x + 62, y + 22), (x + 94, y + h - 12), (x + 78, y + h - 12)], (190, 176, 146))
        cv.fill_rect(x + 58, y + h - 26, 8, 14, INK)
        for rx in range(x + 12, x + w - 8, 18):
            cv.line(rx, y + 8, rx - 5, y + 22, SEA)
            cv.line(rx + 8, y + 30, rx + 3, y + 44, SEA)
        cv.fill_rect(x + 100, y + h - 16, 30, 4, SEA)
    elif key == "korea":
        # courthouse columns + gavel
        cv.fill_rect(x, y + h - 14, w, 14, (120, 118, 108))
        cv.fill_rect(x + 16, y + 12, w - 32, 8, INK)
        cv.poly([(x + 40, y + 12), (cx, y - 2), (x + w - 40, y + 12)], GOLD)
        for colx in (x + 28, x + 58, x + 88, x + 118):
            cv.fill_rect(colx, y + 20, 8, h - 34, CARD)
            cv.rect(colx, y + 20, 8, h - 34, INK)
        cv.fill_rect(x + 20, y + h - 22, w - 40, 8, INK)
        cv.fill_rect(cx - 16, y + 30, 32, 8, (150, 90, 50))
        cv.fill_rect(cx + 12, y + 34, 16, 4, (150, 90, 50))
    elif key == "jobs":
        # bar chart, last bar tallest, with 92K tag
        cv.fill_rect(x, y + h - 14, w, 2, INK)
        bars = [14, 20, 12, 26, 18, 34]
        bw = 12
        for i, bh in enumerate(bars):
            bx = x + 14 + i * 20
            cv.fill_rect(bx, y + h - 14 - bh, bw, bh, GRASS if i < 5 else ORANGE)
        cv.text(x + 14, y + 6, "92K", 2, ORANGE)
    elif key == "clipper":
        # Earth + probe + trajectory arc
        cv.circle(x + 30, y + h - 24, 22, SEA)
        cv.poly([(x + 18, y + h - 30), (x + 30, y + h - 42), (x + 40, y + h - 28)], GRASS)
        cv.poly([(x + 24, y + h - 12), (x + 36, y + h - 20), (x + 44, y + h - 10)], GRASS)
        for i in range(0, 100, 4):
            xx = x + 34 + i
            yy = y + h - 40 - int(0.004 * i * i) + i // 6
            cv.px(xx, yy, GOLD)
            cv.px(xx + 1, yy, GOLD)
        # probe: body + two solar panels
        px_, py_ = x + w - 46, y + 26
        cv.fill_rect(px_ - 16, py_ - 3, 32, 6, INK)
        cv.fill_rect(px_ - 6, py_ - 8, 12, 16, GOLD)
        cv.fill_rect(px_ - 34, py_ - 6, 16, 12, (90, 110, 160))
        cv.fill_rect(px_ + 18, py_ - 6, 16, 12, (90, 110, 160))
    elif key == "riyadh":
        # tall tower + falling debris + smoke
        cv.fill_rect(x, y + h - 12, w, 12, (120, 118, 108))
        cv.fill_rect(cx - 12, y + 8, 24, h - 20, (96, 92, 86))
        for wy in range(y + 16, y + h - 16, 12):
            cv.fill_rect(cx - 6, wy, 12, 5, GOLD)
        cv.poly([(cx - 12, y + 8), (cx, y - 2), (cx + 12, y + 8)], INK)
        cv.circle(cx + 26, y + 18, 8, (150, 148, 142))
        cv.circle(cx + 34, y + 12, 6, (168, 166, 160))
        for dx, dy in ((18, 30), (30, 44), (-22, 52), (10, 62)):
            cv.fill_rect(cx + dx, y + dy, 4, 4, RED)
    cv.clear_clip()


# ---------------------------------------------------------------- data
# 13 scenes: 1 feature + 12 small cards. All facts verified 4 Dec 2026
# (see progress file). Kicker uses " - " separators; ASCII only.
FEATURE = {
    "num": 1, "art": "mall",
    "kicker": "UKRAINE - RUSSIA - WAR",
    "headline": "Mall hit in Kyiv kills 4 as raids go on",
    "body": ("A missile hit the roof of the Oasis mall in Obolon: 4 dead, "
             "12 hurt. A fifth civilian died elsewhere in Kyiv; 23 were "
             "hurt across the capital on Thursday morning, the third "
             "straight day of daytime raids. Wednesday's toll rose to 24."),
    "why": ("WHY IT MATTERS: Russia is stepping up long-range strikes as "
            "Ukraine's air defences run short, and Europe weighs a response."),
    "badge": "4 KILLED",
    "source": "AP - REUTERS", "status": "CONFIRMED",
}

SCENES = [
    {"num": 2, "art": "elnino", "kicker": "GLOBAL - CLIMATE - WMO",
     "headline": "STRONGEST EL NINO ON RECORD",
     "body": "WMO: strongest El Nino since 1950. Seas 3.6C above normal; to Mar 2027.",
     "badge": "STRONGEST", "source": "UN - WMO", "status": "OFFICIAL DATA"},
    {"num": 3, "art": "quake", "kicker": "TURKEY - THU 15:01",
     "headline": "QUAKE 5.5 SHAKES CORUM",
     "body": "AFAD: M5.5 in Iskilip, Corum, 15:01. Felt in Ankara; M3.9 aftershock.",
     "badge": "5.5", "source": "REUTERS - AFAD", "status": "CONFIRMED"},
    {"num": 4, "art": "kim", "kicker": "CHINA - N. KOREA",
     "headline": "KIM HEADS HOME AFTER XI TALKS",
     "body": "Kim leaves China after 2 days with Xi. First state visit since 1982.",
     "badge": "VISIT ENDS", "source": "YONHAP", "status": "CONFIRMED"},
    {"num": 5, "art": "nepal", "kicker": "NEPAL - THURSDAY",
     "headline": "NEPAL DECLARES 3,915 DEAD",
     "body": "3,915 missing from Aug floods declared dead. Toll now 5,366.",
     "badge": "5,366 TOLL", "source": "REUTERS - AP", "status": "CONFIRMED"},
    {"num": 6, "art": "india", "kicker": "INDIA - THURSDAY",
     "headline": "INDIA PASSES WOMEN'S QUOTA",
     "body": "Rajya Sabha passes quota bills 177-65. Lok Sabha to 850, 33% women.",
     "badge": "177-65", "source": "IANS", "status": "CONFIRMED"},
    {"num": 7, "art": "chip", "kicker": "USA - SENATE",
     "headline": "HUANG CONCEDES CHIPS IN CHINA",
     "body": "Nvidia chief admits under oath some chips were diverted to China.",
     "badge": "CHIPS", "source": "ENGADGET - BLOOMBERG", "status": "REPORTED"},
    {"num": 8, "art": "boat", "kicker": "MAURITANIA - BOAT",
     "headline": "BOAT TOLL PUT AT 224",
     "body": "Senegal-to-Canaries boat sank near Nouadhibou: 395 aboard, 171 survived.",
     "badge": "224 DEAD", "source": "BBC", "status": "REPORTED"},
    {"num": 9, "art": "gaza", "kicker": "GAZA - WINTER",
     "headline": "WINTER RAIN FLOODS GAZA CAMPS",
     "body": "Storm rain floods tents and a Nasser ward. 1.5m displaced face the cold.",
     "badge": "20,000+ TENTS", "source": "MSF - ANADOLU", "status": "CONFIRMED"},
    {"num": 10, "art": "korea", "kicker": "S. KOREA - COURT",
     "headline": "KEON HEE TERM MADE FINAL",
     "body": "Top court finalises 5-year term for gift bribes; 9 years in all.",
     "badge": "5 YEARS", "source": "AP - KOREA HERALD", "status": "CONFIRMED"},
    {"num": 11, "art": "jobs", "kicker": "USA - ECONOMY",
     "headline": "JOBS REPORT DUE TODAY",
     "body": "Payrolls due 13:30 GMT: +92K seen. ADP +76K.",
     "badge": "92K FORECAST", "source": "NEWSQUAWK", "status": "SCHEDULED"},
    {"num": 12, "art": "clipper", "kicker": "SPACE - THU 20:14 UTC",
     "headline": "CLIPPER SLINGSHOTS PAST EARTH",
     "body": "NASA Jupiter probe flies past at 3,200 km. 9 instruments on.",
     "badge": "20:14 UTC", "source": "NASA", "status": "SCHEDULED"},
    {"num": 13, "art": "riyadh", "kicker": "SAUDI - EARLY THU",
     "headline": "DEBRIS HITS RIYADH TOWER",
     "body": "Houthi debris hits Olaya tower: 2 Saudis, 2 Egyptians hurt.",
     "badge": "4 INJURED", "source": "AL JAZEERA", "status": "REPORTED"},
]

ALSO_ON = [
    "AUSTRALIA: M5.3 quake in Mackay",
    "USA: Pentagon Arctic draft",
    "PHILIPPINES: Sara trial, Day 48",
    "ARGENTINA: $8.7bn copper deal",
    "SPAIN: Outdoor poultry banned",
    "UN: Famine warnings flashing red",
    "BANGLADESH: Hasina delays return",
    "OIL: Brent $95.53, third day up",
    "JAPAN: Type-25 launchers arrive",
    "USA: High court hears AR-15 case",
    "S. KOREA: Inflation eases 2.7%",
    "MARKETS: Fed hike priced 95%",
    "E. CHINA SEA: PLA patrols up",
    "S. AFRICA: 122 bodies in probe",
    "YEN: Yen at 161.47; chiefs meet",
    "VIETNAM: Aussie held on gun rap",
    "CUBA: Crowds strip sunken ship",
    "USA: Judge ends Maine case",
    "UNESCO: Baklava joins heritage",
    "AUSTRALIA: ASIO copycat warning",
    "S. KOREA: Retirement age to 65",
    "C. AFRICA: Fire hurts deportees",
    "LEBANON: Hezbollah warns strife",
    "MEXICO: Floods hit Tijuana",
    "EU: Car papers allowed on phones",
    "S. SUDAN: Poll fees decried",
    "MALAYSIA: Muhyiddin cleared",
]

TIMELINE = [
    ("00:40 UTC", "US judge ends Maine case"),
    ("05:33 UTC", "Fire hurts US deportees"),
    ("10:15 KST", "Keon Hee term made final"),
    ("12:01 GMT", "Quake 5.5 hits Corum"),
    ("13:30 GMT", "US jobs report due today"),
    ("20:14 UTC", "Clipper flies past Earth"),
]

# (lon, lat) per scene number, for the map pins.
PINS = {
    1: (30, 50), 2: (7, 46), 3: (35, 39), 4: (124, 39), 5: (84, 28),
    6: (77, 28), 7: (-77, 39), 8: (-16, 20), 9: (34, 31), 10: (127, 37),
    11: (-74, 40), 12: (-80, 28), 13: (47, 25),
}

# Label offsets (dx, dy) so clustered pins do not overlap.
PIN_LABELS = {
    1: (10, -12), 2: (-16, -10), 3: (-14, -14), 4: (2, -16), 5: (-16, -14),
    6: (16, 8), 7: (-16, -8), 8: (0, -14), 9: (12, -12), 10: (12, 10),
    11: (14, 2), 12: (0, 14), 13: (16, 10),
}

# Coarse continent outlines (lon, lat), equirectangular, drawn schematically.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-55, 60),
     (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-140, 60), (-168, 66)],
    # South America
    [(-80, 10), (-60, 9), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -38), (-65, -45), (-70, -52), (-73, -35), (-70, -18),
     (-80, -5), (-80, 10)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
     (43, 12), (51, 11), (40, -5), (40, -18), (33, -26), (20, -35),
     (12, -18), (9, -1), (-8, 4), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 56),
     (18, 56), (21, 55), (24, 60), (30, 62), (30, 70), (40, 68),
     (45, 66), (40, 60), (30, 60), (28, 55), (23, 54), (19, 45),
     (12, 44), (8, 38), (0, 39), (-10, 36)],
    # Asia
    [(40, 68), (55, 70), (70, 73), (90, 75), (110, 74), (130, 72),
     (160, 66), (162, 60), (150, 59), (142, 50), (135, 43), (127, 39),
     (122, 31), (120, 22), (110, 20), (105, 9), (100, 7), (97, 16),
     (92, 21), (88, 22), (80, 13), (77, 8), (72, 20), (66, 25),
     (60, 25), (52, 26), (48, 30), (43, 38), (40, 44), (40, 55), (40, 68)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (132, -32),
     (137, -35), (140, -38), (146, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (136, -12), (130, -13), (122, -17),
     (113, -22)],
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (222, 232, 228))
    cv.rect(x, y, w, h, INK)
    cv.text(x + 6, y + 4, "WHERE IT HAPPENED", 1, INK)
    mx0, my0, mw, mh = x + 8, y + 18, w - 16, h - 24
    def proj(lon, lat):
        px = mx0 + int((lon + 170) / 360.0 * mw)
        py = my0 + int((85 - lat) / 140.0 * mh)
        return (px, py)
    for cont in CONTINENTS:
        cv.poly([proj(lo, la) for lo, la in cont], (150, 158, 140))
    for num, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        dx, dy = PIN_LABELS[num]
        lx, ly = px + dx, py + dy
        cv.line(px, py, lx, ly, INK)
        cv.circle(px, py, 3, ORANGE)
        cv.circle(lx, ly, 7, FOREST)
        cv.text(lx - 2, ly - 3, str(num), 1, WHITE)


# ---------------------------------------------------------------- layout
def build():
    cv = Canvas()
    MX = 24
    # ---- masthead
    cv.fill_rect(0, 0, W, 104, FOREST)
    cv.fill_rect(0, 104, W, 4, ORANGE)
    cv.text(MX, 12, "THE WORLD IN ONE DAY", 2, GOLD)
    cv.text_right(W - MX, 14, "40 STORIES - 19 REGIONS - 13 SCENES", 1, GOLD)
    cv.text_center(W // 2, 36, "FRIDAY 4 DECEMBER 2026", 4, CREAM)
    cv.text_center(W // 2, 76, "THE DAY IN ONE IMAGE - EVERY REGION, EVERY BEAT", 1, GOLD)
    # ---- timeline strip
    cv.fill_rect(MX, 112, W - 2 * MX, 46, PANEL)
    cv.rect(MX, 112, W - 2 * MX, 46, LINE)
    cv.text(MX + 8, 118, "THE DAY, HOUR BY HOUR", 1, FOREST)
    slot_w = (W - 2 * MX - 16) // 6
    for i, (t, label) in enumerate(TIMELINE):
        sx = MX + 8 + i * slot_w
        if i:
            cv.vline(sx - 4, 132, 22, LINE)
        cv.text(sx, 130, t, 1, ORANGE)
        for j, ln in enumerate(wrap_text(label, slot_w - 12, 1)):
            cv.text(sx, 140 + j * 9, ln, 1, INK)
    # ---- feature
    fy, fh = 166, 238
    cv.fill_rect(MX, fy, W - 2 * MX, fh, CARD)
    cv.rect(MX, fy, W - 2 * MX, fh, INK)
    fx, fw = MX + 16, 560
    ax, ay, aw, ah = 624, fy + 12, 360, 200
    scene_art(cv, FEATURE["art"], ax, ay, aw, ah)
    cv.rect(ax, ay, aw, ah, INK)
    cv.fill_rect(ax, ay, 110, 22, RED)
    cv.text(ax + 8, ay + 4, FEATURE["badge"], 2, WHITE)
    cv.text(fx, fy + 12, FEATURE["kicker"], 1, ORANGE)
    hy = fy + 26
    for j, ln in enumerate(wrap_text(FEATURE["headline"], fw, 3)):
        cv.text(fx, hy + j * 21, ln, 3, INK)
    by = hy + 2 * 21 + 8
    for j, ln in enumerate(wrap_text(FEATURE["body"], fw, 1)):
        cv.text(fx, by + j * 9, ln, 1, INK)
    wy = by + 3 * 9 + 10
    cv.fill_rect(fx, wy, fw, 34, PANEL)
    for j, ln in enumerate(wrap_text(FEATURE["why"], fw - 12, 1)):
        cv.text(fx + 6, wy + 4 + j * 9, ln, 1, FOREST)
    sy = fy + fh - 20
    cv.text(fx, sy, FEATURE["source"], 1, MUTED)
    cv.fill_rect(fx + 220, sy - 2, 96, 14, FOREST)
    cv.text(fx + 226, sy, FEATURE["status"], 1, WHITE)
    # ---- small cards grid
    cw, ch, gap = 238, 118, 8
    gy0 = 412
    for idx, sc in enumerate(SCENES):
        r, c = divmod(idx, 4)
        x = MX + c * (cw + gap)
        y = gy0 + r * (ch + gap)
        cv.fill_rect(x, y, cw, ch, CARD)
        cv.rect(x, y, cw, ch, LINE)
        scene_art(cv, sc["art"], x + 1, y + 1, cw - 2, 42)
        cv.fill_rect(x + 1, y + 1, 14, 12, FOREST)
        cv.text(x + 4, y + 2, str(sc["num"]), 1, WHITE)
        cv.text(x + 8, y + 48, sc["kicker"], 1, ORANGE)
        hy2 = y + 60
        for j, ln in enumerate(wrap_text(sc["headline"], cw - 16, 2)[:2]):
            cv.text(x + 8, hy2 + j * 14, ln, 2, INK)
        by2 = hy2 + 28
        for j, ln in enumerate(wrap_text(sc["body"], cw - 16, 1)[:3]):
            cv.text(x + 8, by2 + j * 9, ln, 1, INK)
        # source + badge at card bottom
        cv.text(x + 8, y + ch - 11, sc["source"], 1, MUTED)
        cv.text_right(x + cw - 8, y + ch - 11, sc["status"], 1, FOREST)
    # ---- bottom: map + also-on
    by0, bh = 790, 168
    draw_map(cv, MX, by0, 336, bh)
    ax0 = MX + 336 + 16
    cv.text(ax0, by0, "ALSO ON FRIDAY - 27 MORE STORIES", 1, FOREST)
    cv.hline(ax0, by0 + 12, W - MX - ax0, ORANGE)
    col_w = 196
    for i, item in enumerate(ALSO_ON):
        col, row = divmod(i, 9)
        ix = ax0 + col * (col_w + 18)
        iy = by0 + 20 + row * 17
        cv.text(ix, iy, item, 1, INK)
    # ---- footer
    cv.fill_rect(0, 966, W, 3, ORANGE)
    cv.text(MX, 976,
            "NOT 4 DECEMBER: Buffett and Caine died 1 Dec - Estonia shut its Russia border 1 Dec - Nigeria attack 30 Nov-1 Dec",
            1, MUTED)
    cv.text(MX, 994,
            "Drawn from AP, Reuters, BBC, WMO, AFAD, Yonhap, IANS - Friday 4 December 2026 - Built by an AI agent for make.fun",
            1, MUTED)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    data = png_bytes(build())
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
