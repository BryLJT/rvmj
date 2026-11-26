"""Draw 30 sample 8-bit badges (32x32, 8 frames each) as three sprite sheets.

Sheet layout: one row per badge (10 rows), one column per frame (8 columns).
"""
import math
import random
import sys
from PIL import Image

S = 32
FRAMES = 8

PAL = {
    'K': (20, 20, 34), 'W': (255, 253, 248), 'w': (217, 209, 197), 'v': (240, 232, 214),
    'R': (228, 59, 68), 'r': (162, 38, 51), 'G': (62, 137, 72), 'g': (38, 92, 66), 'L': (99, 199, 77),
    'B': (0, 153, 219), 'b': (18, 78, 137), 'Y': (254, 174, 52), 'y': (254, 231, 97), 'o': (184, 111, 80),
    'O': (247, 118, 34), 'P': (181, 80, 136), 'C': (44, 232, 245), 'S': (139, 155, 180), 's': (90, 105, 136),
    'N': (38, 43, 68), 'n': (24, 20, 37), 'T': (194, 133, 105), 't': (116, 63, 57), 'D': (63, 40, 50),
}

FONT = {
    '0': ['111', '101', '101', '101', '111'], '1': ['010', '110', '010', '010', '111'],
    '2': ['111', '001', '111', '100', '111'], '3': ['111', '001', '011', '001', '111'],
    '4': ['101', '101', '111', '001', '001'], '5': ['111', '100', '111', '001', '111'],
    '6': ['111', '100', '111', '101', '111'], '7': ['111', '001', '010', '010', '010'],
    '8': ['111', '101', '111', '101', '111'], '9': ['111', '101', '111', '001', '111'],
    'K': ['101', '101', '110', '101', '101'], '+': ['000', '010', '111', '010', '000'],
}


class C:
    def __init__(self):
        self.p = {}

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < S and 0 <= y < S and c:
            self.p[(x, y)] = c

    def rect(self, x, y, w, h, c):
        for i in range(int(w)):
            for j in range(int(h)):
                self.px(x + i, y + j, c)

    def box(self, x, y, w, h, fill, edge='K'):
        self.rect(x, y, w, h, edge)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def line(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        e = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * e
            if e2 >= dy:
                e += dy
                x0 += sx
            if e2 <= dx:
                e += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.5:
                    self.px(x, y, c)

    def ring(self, cx, cy, r, c):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            for y in range(int(cy - r - 1), int(cy + r + 2)):
                d = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
                if r - 0.6 <= d <= r + 0.4:
                    self.px(x, y, c)

    def text(self, s, x, y, c, k=1, shadow=None):
        cx = x
        for ch in s:
            g = FONT[ch]
            for j, rowbits in enumerate(g):
                for i, b in enumerate(rowbits):
                    if b == '1':
                        if shadow:
                            self.rect(cx + i * k + 1, y + j * k + 1, k, k, shadow)
                        self.rect(cx + i * k, y + j * k, k, k, c)
            cx += 4 * k

    def outline(self, c='K'):
        add = []
        for (x, y) in list(self.p):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in self.p and 0 <= q[0] < S and 0 <= q[1] < S:
                    add.append(q)
        for q in add:
            self.p[q] = c

    def sparkle(self, x, y, size, c='W'):
        if size <= 0:
            return
        self.px(x, y, c)
        for i in range(1, size + 1):
            for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)):
                self.px(x + dx, y + dy, c if i < size else 'y')


def tw(s, d=0):
    return len(s) * 4 * d - d if d else len(s) * 4 - 1


def mini_tile(c, x, y, w, h, mark):
    """A small mahjong tile: ivory face, dark edge, green back strip at the bottom."""
    c.box(x, y, w, h, 'W')
    c.rect(x + 1, y + h - 2, w - 2, 1, 'G')
    if mark:
        mark(c, x + 1, y + 1, w - 2, h - 3)


def m_dot(col):
    return lambda c, x, y, w, h: c.rect(x + w // 2 - (1 if w > 3 else 0), y + h // 2 - 1, 2 if w > 3 else 1, 2, col)


def m_zhong(c, x, y, w, h):
    cx = x + w // 2
    c.rect(cx - 2, y + 2, 5, 3, 'R')
    c.rect(cx - 1, y + 3, 3, 1, 'W')
    c.rect(cx, y + 1, 1, h - 2, 'R')


THIRTEEN = ['B', 'B', 'G', 'G', 'R', 'R', 'b', 'b', 'S', 'S', 'R', 'G', 'B']


# ---------------- Thirteen Wonders ----------------
def tw1(c, f):  # tile rack with a shine sweeping across
    c.text('13', 9, 3, 'y', 2, 'o')
    for i in range(13):
        x = 3 + i * 2
        c.rect(x, 17, 2, 9, 'W' if i % 2 == 0 else 'v')
        c.rect(x, 18, 2, 2, THIRTEEN[i])
    c.rect(2, 26, 28, 3, 'o')
    c.rect(2, 29, 28, 1, 't')
    sx = 1 + f * 4
    for j in range(17, 26):
        c.px(sx, j, 'y')
        c.px(sx + 1, j, 'y')
    c.outline()


def tw2(c, f):  # big tile reading 13, corner sparkles
    c.box(7, 4, 18, 24, 'W')
    c.rect(8, 24, 16, 3, 'G')
    c.text('13', 9, 9, 'R', 2)
    a = [2, 1, 0, 0, 0, 1, 2, 1][f]
    b = [0, 0, 1, 2, 2, 1, 0, 0][f]
    c.sparkle(4, 4, a)
    c.sparkle(27, 26, b)
    c.sparkle(27, 6, [0, 1, 0, 0, 1, 0, 0, 1][f])


def tw3(c, f):  # 13 jewels orbiting a red-dragon tile
    off = f * (2 * math.pi / 13) / 2
    for i in range(13):
        a = off + i * 2 * math.pi / 13
        x, y = 16 + 12.5 * math.cos(a), 16 + 12.5 * math.sin(a)
        c.rect(round(x) - 1, round(y) - 1, 2, 2, THIRTEEN[i])
    mini_tile(c, 11, 9, 10, 14, m_zhong)


def tw4(c, f):  # crown studded with 13 jewels that twinkle in turn
    c.rect(4, 14, 24, 10, 'Y')
    for x, h in ((4, 8), (10, 5), (15, 9), (21, 5), (26, 8)):
        c.rect(x, 14 - h, 3 if x != 15 else 3, h, 'Y')
        c.rect(x + 1, 13 - h, 1, 1, 'y')
    c.rect(4, 24, 24, 2, 'o')
    for i in range(13):
        x = 4 + i * 2 - (1 if i > 6 else 0) + (1 if i > 6 else 0)
        col = THIRTEEN[i]
        if i in (f % 13, (f + 5) % 13, (f + 9) % 13):
            col = 'W'
        c.px(3 + i * 2, 19, col)
        c.px(3 + i * 2, 20, col)
    c.outline()


def tw5(c, f):  # a tile flipping over: dragon face, then green back
    widths = [20, 16, 10, 4, 4, 10, 16, 20]
    w = widths[f]
    x = 16 - w // 2
    back = f in (3, 4, 5, 6) and f not in ()
    back = f in (3, 4, 5)
    c.rect(x, 5, w, 22, 'K')
    c.rect(x + 1, 6, w - 2, 20, 'G' if back else 'W')
    if not back and w >= 10:
        cx = 16
        c.rect(cx - 4, 11, 9, 6, 'R')
        c.rect(cx - 2, 13, 5, 2, 'W')
        c.rect(cx, 8, 1, 15, 'R')
    if back:
        c.rect(x + 1, 6, max(w - 2, 0), 2, 'L')
    c.sparkle(26, 6, 2 if f == 0 else (1 if f == 7 else 0))


def tw6(c, f):  # 13 tiles fan out from a stack
    spread = [0, 0.7, 1.3, 1.7, 2.0, 2.0, 2.0, 2.0][f]
    for i in range(13):
        x = round(13 + (i - 6) * spread)
        y = round(12 + abs(i - 6) * spread * 0.5)
        c.rect(x, y, 5, 11, 'W')
        c.rect(x, y, 1, 11, 'S')
        c.rect(x, y + 9, 5, 2, 'G')
        c.rect(x + 2, y + 3, 2, 2, THIRTEEN[i])
    c.outline()
    if f >= 5:
        c.sparkle(16, 5, [0, 0, 0, 0, 0, 1, 2, 1][f])


def tw7(c, f):  # treasure chest opens and tiles pop out
    lid = [0, 0, 1, 2, 3, 3, 3, 3][f]
    c.box(6, 17, 20, 11, 'o')
    c.rect(7, 21, 18, 1, 't')
    c.rect(15, 20, 2, 3, 'Y')
    c.box(6, 12 - lid * 2, 20, 6, 'o')
    c.rect(7, 13 - lid * 2, 18, 1, 'T')
    if lid >= 2:
        rise = [0, 0, 0, 2, 4, 6, 7, 7][f]
        for i, col in enumerate(('R', 'G', 'B')):
            c.box(9 + i * 5, 15 - rise + (i % 2), 4, 6, 'W')
            c.px(10 + i * 5, 17 - rise + (i % 2), col)
            c.px(11 + i * 5, 17 - rise + (i % 2), col)
        c.sparkle(26, 6, [0, 0, 0, 1, 2, 1, 0, 1][f])


def tw8(c, f):  # 13 stars joined as a constellation on a night sky
    c.disc(16, 16, 14.4, 'N')
    stars = [(6, 10), (10, 6), (16, 5), (22, 6), (26, 10), (27, 16), (24, 22), (19, 26), (13, 26), (8, 22), (5, 16), (12, 15), (20, 15)]
    for a, b in zip(stars, stars[1:11] + [stars[0]]):
        c.line(a[0], a[1], b[0], b[1], 'S')
    c.line(12, 15, 20, 15, 'S')
    for i, (x, y) in enumerate(stars):
        bright = (i + f) % 4 == 0
        c.sparkle(x, y, 2 if bright else 1, 'W')


def tw9(c, f):  # trophy cup with 13 and a flickering flame
    c.rect(8, 9, 16, 10, 'Y')
    c.rect(9, 19, 14, 2, 'Y')
    c.rect(11, 21, 10, 2, 'Y')
    c.rect(14, 23, 4, 3, 'o')
    c.rect(10, 26, 12, 3, 'o')
    c.rect(5, 10, 3, 6, 'Y')
    c.rect(24, 10, 3, 6, 'Y')
    c.rect(9, 10, 2, 8, 'y')
    c.text('13', 11, 11, 'r')
    c.outline()
    flame = [(0, 0), (1, -1), (0, -2), (-1, -1), (0, 0), (1, 0), (0, -1), (-1, 0)][f]
    fx, fy = 16 + flame[0], 3 + flame[1]
    c.rect(fx - 2, fy + 2, 5, 3, 'O')
    c.rect(fx - 1, fy, 3, 3, 'O')
    c.rect(fx - 1, fy + 3, 3, 2, 'y')
    c.px(fx, fy - 1, 'O')


def tw10(c, f):  # pulsing portal rings around a tile
    cols = ['B', 'G', 'R', 'P', 'C', 'Y']
    for k in range(4):
        r = 6 + ((k * 3 + f) % 12)
        c.ring(16, 16, r, cols[(k + f // 2) % len(cols)])
    mini_tile(c, 12, 10, 9, 13, m_zhong)


# ---------------- 100 games ----------------
def dg_digits(c, s, x, y, col, k=1):
    c.text(s, x, y, col, k)


def g1(c, f):  # odometer rolling up to 100
    c.box(2, 9, 28, 15, 'n')
    seq = ['098', '098', '099', '099', '100', '100', '100', '100']
    s = seq[f]
    for i, ch in enumerate(s):
        c.box(4 + i * 8, 11, 8, 11, 'W' if s == '100' and f in (4, 6) else 'v')
        c.text(ch, 5 + i * 8, 12 - 0, 'K', 2) if False else None
        g = FONT[ch]
        for j, rowbits in enumerate(g):
            for ii, b in enumerate(rowbits):
                if b == '1':
                    c.rect(6 + i * 8 + ii, 13 + j * 1 + j // 2, 1, 1 + (j % 2), 'R' if s == '100' else 'K')
    c.rect(2, 25, 28, 2, 's')
    if s == '100':
        c.sparkle(28, 6, [0, 0, 0, 0, 2, 1, 2, 1][f])


def chip(c, x, y, col):
    c.rect(x + 1, y, 10, 4, col)
    c.rect(x, y + 1, 12, 2, col)
    c.rect(x + 3, y + 1, 2, 2, 'W')
    c.rect(x + 7, y + 1, 2, 2, 'W')


def g2(c, f):  # chip stack grows chip by chip
    cols = ['R', 'B', 'G', 'Y', 'P', 'R', 'B', 'G']
    for i in range(min(f, 6) + 1):
        chip(c, 10, 26 - i * 3, cols[i])
    c.outline()
    if f == 7:
        c.text('100', 11, 1, 'Y')
        c.sparkle(27, 3, 2)


def g3(c, f):  # calendar page flips to 100
    c.box(5, 6, 22, 23, 'W')
    c.rect(6, 7, 20, 5, 'R')
    for x in (10, 21):
        c.rect(x, 4, 2, 5, 'S')
    lift = [0, 2, 5, 8, 0, 0, 0, 0][f]
    if lift:
        c.rect(6, 12 - 0, 20, 16, 'v')
        c.rect(6, 28 - lift * 2, 20, lift * 2, 'w')
        c.text('99', 10, 15, 's', 2)
    else:
        c.text('100', 11, 16, 'K')
        c.text('100', 11, 16, 'R') if f in (4, 6) else None
        c.sparkle(27, 27, [0, 0, 0, 0, 2, 1, 2, 0][f])


def g4(c, f):  # top-down table with four seats and shuffling tiles
    c.box(5, 5, 22, 22, 'G')
    c.rect(6, 6, 20, 20, 'g')
    c.rect(7, 7, 18, 18, 'G')
    for x, y in ((15, 1), (15, 28), (1, 15), (28, 15)):
        c.box(x, y, 3, 3, 'T')
    rnd = random.Random(f)
    for _ in range(9):
        x, y = rnd.randint(9, 21), rnd.randint(9, 21)
        c.rect(x, y, 2, 3, 'W')
        c.px(x, y + 2, 'L')
    if f % 4 == 3:
        c.rect(9, 12, 15, 9, 'g')
        c.text('100', 11, 14, 'y')


def g5(c, f):  # medal swinging on its ribbon
    sw = [-2, -1, 0, 1, 2, 1, 0, -1][f]
    c.line(10, 0, 14 + sw, 12, 'B')
    c.line(11, 0, 15 + sw, 12, 'B')
    c.line(22, 0, 18 + sw, 12, 'R')
    c.line(21, 0, 17 + sw, 12, 'R')
    c.disc(16 + sw, 20, 9, 'K')
    c.disc(16 + sw, 20, 8, 'Y')
    c.ring(16 + sw, 20, 6, 'o')
    c.text('100', 11 + sw, 18, 'r')
    c.px(12 + sw, 14, 'y')
    c.px(11 + sw, 15, 'y')


def die(c, x, y, n):
    c.box(x, y, 9, 9, 'W')
    spots = {1: [(4, 4)], 2: [(2, 2), (6, 6)], 3: [(2, 2), (4, 4), (6, 6)], 4: [(2, 2), (6, 2), (2, 6), (6, 6)],
             5: [(2, 2), (6, 2), (4, 4), (2, 6), (6, 6)], 6: [(2, 2), (6, 2), (2, 4), (6, 4), (2, 6), (6, 6)]}
    for sx, sy in spots[n]:
        c.px(x + sx, y + sy, 'R' if n == 1 else 'K')


def g6(c, f):  # two dice tumbling, 100 below
    hop = [0, 3, 5, 3, 0, 2, 0, 0][f]
    hop2 = [2, 0, 3, 5, 3, 0, 1, 0][f]
    die(c, 5, 10 - hop, [3, 5, 2, 6, 4, 1, 6, 6][f])
    die(c, 18, 10 - hop2, [4, 1, 6, 2, 5, 3, 6, 6][f])
    c.rect(3, 21, 26, 1, 's')
    c.text('100', 10, 24, 'y')
    c.outline('K') if False else None


def g7(c, f):  # tally marks drawn stroke by stroke
    c.box(2, 4, 28, 24, 'g')
    strokes = min(f + 1, 8)
    groups = [(4, 8), (16, 8), (4, 17), (16, 17)]
    n = 0
    for gx, gy in groups:
        for k in range(4):
            if n < strokes * 2:
                c.rect(gx + 1 + k * 2, gy, 1, 7, 'W')
            n += 1
        if n <= strokes * 2:
            c.line(gx, gy + 6, gx + 9, gy + 1, 'y')
    if f == 7:
        c.sparkle(27, 6, 2)


def g8(c, f):  # hourglass with sand running down
    c.rect(7, 3, 18, 2, 'o')
    c.rect(7, 27, 18, 2, 'o')
    for y in range(5, 27):
        half = abs(y - 16)
        w = 2 + half
        c.px(16 - w, y, 'S')
        c.px(15 + w, y, 'S')
    top = 8 - f
    for y in range(16 - max(top, 0), 16):
        w = 1 + abs(y - 16)
        c.rect(16 - w + 1, y, 2 * w - 2, 1, 'y')
    for y in range(26 - f, 26):
        w = 1 + abs(y - 16)
        c.rect(16 - w + 1, y, 2 * w - 2, 1, 'Y')
    if f < 7:
        c.rect(16, 16, 1, 9 - f, 'y')
    c.text('100', 10, 29, 'W') if False else None


def g9(c, f):  # shield with 100 and a sweeping shine
    for y in range(4, 29):
        if y < 20:
            w = 11
        else:
            w = 11 - (y - 19) * 1.2
        c.rect(16 - int(w), y, int(w) * 2, 1, 'B')
    c.outline()
    c.rect(7, 6, 18, 1, 'C')
    c.text('100', 10, 13, 'W')
    sx = -4 + f * 5
    for k in range(10):
        x, y = sx + k, 26 - k * 2
        if (x, y) in c.p and c.p[(x, y)] == 'B':
            c.px(x, y, 'C')
            c.px(x, y - 1, 'C')


def g10(c, f):  # a tile wall built row by row
    rows = min(f + 1, 5)
    for r in range(rows):
        y = 25 - r * 4
        for i in range(6):
            c.rect(4 + i * 4 + (r % 2) * 2, y, 4, 4, 'K')
            c.rect(5 + i * 4 + (r % 2) * 2, y + 1, 2, 2, 'W' if (i + r) % 3 else 'v')
            c.px(5 + i * 4 + (r % 2) * 2, y + 3, 'G')
    if f >= 5:
        c.box(6, 2, 20, 7, 'R')
        c.text('100', 10, 3, 'W')


# ---------------- +1,000 points ----------------
def w1(c, f):  # spinning gold coin marked 1K
    widths = [22, 18, 12, 4, 4, 12, 18, 22]
    w = widths[f]
    for y in range(5, 28):
        d = (y - 16.5) / 11.5
        half = int((w / 2) * math.sqrt(max(0, 1 - d * d)))
        if half:
            c.rect(16 - half, y, half * 2, 1, 'Y')
    c.outline()
    if w >= 18:
        c.text('1K', 11, 12, 'o', 1)
        c.text('1K', 10, 11, 'y', 1)
    if w <= 4:
        c.rect(15, 6, 2, 21, 'o')
    c.sparkle(26, 5, 2 if f == 0 else 0)


def w2(c, f):  # stacked gold bars with a moving gleam
    for (x, y) in ((4, 22), (13, 22), (22, 22), (8, 16), (17, 16), (12, 10)):
        c.rect(x, y, 8, 5, 'Y')
        c.rect(x + 1, y, 6, 1, 'y')
        c.rect(x, y + 4, 8, 1, 'o')
    c.outline()
    gx = f * 4
    for k in range(5):
        x, y = gx + k, 26 - k * 4
        for yy in range(y, y + 4):
            if c.p.get((x, yy)) in ('Y', 'y'):
                c.px(x, yy, 'W')
    c.text('1K', 13, 3, 'y')


def w3(c, f):  # sack of points bouncing, marked 1K
    by = [0, -2, -4, -2, 0, 1, 0, 0][f]
    sq = 1 if f == 5 else 0
    c.disc(16, 20 + by + sq, 10 - 0, 'T')
    c.rect(12, 7 + by, 8, 4, 'T')
    c.rect(11, 10 + by, 10, 2, 't')
    c.rect(13, 5 + by, 2, 2, 'T')
    c.rect(18, 5 + by, 2, 2, 'T')
    c.outline()
    c.text('1K', 12, 18 + by, 'y')
    c.rect(4, 30, 24, 1, 's') if by == 0 else c.rect(8, 30, 16, 1, 's')


def w4(c, f):  # a rising line chart that ends at 1K
    c.rect(3, 4, 1, 25, 'S')
    c.rect(3, 28, 26, 1, 'S')
    pts = [(4, 26), (8, 23), (12, 24), (16, 18), (20, 19), (24, 11), (28, 6)]
    shown = min(f + 1, 6)
    for a, b in zip(pts[:shown], pts[1:shown + 1]):
        c.line(a[0], a[1], b[0], b[1], 'L')
        c.line(a[0], a[1] - 1, b[0], b[1] - 1, 'L')
    if f >= 6:
        c.rect(26, 4, 3, 3, 'L')
        c.text('1K', 6, 4, 'y')
        c.sparkle(28, 5, 1 if f == 6 else 2)


def w5(c, f):  # tall chip tower with a sparkle hopping on top
    cols = ['R', 'B', 'G', 'Y', 'P', 'R', 'B']
    for i in range(7):
        chip(c, 10, 26 - i * 3, cols[i])
    c.outline()
    c.text('1K', 1, 2, 'y')
    pos = [(22, 4), (24, 3), (22, 4), (20, 5), (22, 4), (24, 3), (22, 4), (20, 5)][f]
    c.sparkle(pos[0], pos[1], 2 if f % 2 == 0 else 1)


def w6(c, f):  # a gem whose facets catch the light in turn
    top = [(16, 4), (6, 12), (26, 12)]
    for y in range(4, 13):
        w = int((y - 4) * 1.25)
        c.rect(16 - w, y, 2 * w + 1, 1, 'C')
    for y in range(12, 28):
        w = int((28 - y) * 0.66)
        c.rect(16 - w, y, 2 * w + 1, 1, 'B')
    c.rect(6, 12, 21, 1, 'b')
    c.outline()
    facet = f % 4
    xs = [(9, 13), (13, 17), (17, 21), (21, 24)][facet]
    for y in range(13, 22):
        for x in range(xs[0], xs[1]):
            if c.p.get((x, y)) == 'B':
                c.px(x, y, 'C')
    c.sparkle(8 + facet * 5, 8, 1)


def w7(c, f):  # gold crown marked 1K with a gleam
    c.rect(5, 15, 22, 10, 'Y')
    for x in (5, 15, 24):
        c.rect(x, 8, 3, 7, 'Y')
    for x in (10, 20):
        c.rect(x, 11, 3, 4, 'Y')
    c.rect(5, 25, 22, 2, 'o')
    c.outline()
    c.text('1K', 12, 17, 'r')
    g = [(6, 9), (16, 9), (25, 9), None, None, None, (16, 9), None][f]
    if g:
        c.sparkle(g[0], g[1] - 3, 2)


def w8(c, f):  # rocket climbing through falling stars
    c.rect(13, 6, 6, 16, 'W')
    c.rect(14, 4, 4, 2, 'R')
    c.px(15, 3, 'R')
    c.px(16, 3, 'R')
    c.rect(14, 10, 4, 4, 'B')
    c.rect(10, 18, 3, 5, 'R')
    c.rect(19, 18, 3, 5, 'R')
    c.outline()
    for i in range(6):
        x = (i * 11 + 3) % 30
        if 9 <= x <= 23:
            x = x + 14 if x < 16 else x - 14
        y = (i * 7 + f * 4) % 32
        c.px(x, y, 'S')
        c.px(x, y - 1, 'S')
    c.text('1K', 1, 1, 'Y')
    fl = [3, 5, 4, 6, 3, 5, 4, 6][f]
    c.rect(14, 23, 4, fl, 'O')
    c.rect(15, 23, 2, fl - 1, 'y')
    c.text('1K', 2, 25, 'y') if False else None


def w9(c, f):  # slot machine window landing on 1000
    c.box(1, 6, 30, 20, 'r')
    c.box(3, 9, 26, 12, 'W')
    finals = '1000'
    for i in range(4):
        if f >= 3 + i:
            ch = finals[i]
        else:
            ch = str((f * 3 + i * 4) % 10)
        c.text(ch, 5 + i * 6 + 1, 13, 'K' if f < 7 else 'R')
    lights = 'y' if f % 2 == 0 else 'O'
    for x in range(3, 30, 4):
        c.px(x, 7, lights)
        c.px(x + 2, 24, 'O' if f % 2 == 0 else 'y')
    c.rect(29, 2, 2, 6, 'S')
    c.disc(30, 2, 1.5, 'R')


def w10(c, f):  # chips raining onto a pile marked 1K
    for i in range(3):
        y = (f * 4 + i * 11) % 22 - 4
        x = [2, 24, 2][i]
        c.rect(x, y, 6, 2, ['R', 'B', 'G'][i])
        c.px(x + 2, y, 'W')
    for i, (x, y, col) in enumerate(((5, 26, 'R'), (11, 26, 'B'), (17, 26, 'G'), (23, 26, 'R'), (8, 23, 'Y'), (14, 23, 'P'), (20, 23, 'B'), (11, 20, 'G'), (17, 20, 'Y'))):
        c.rect(x, y, 6, 3, col)
        c.px(x + 2, y + 1, 'W')
    c.text('1K', 12, 12, 'Y' if f % 4 < 2 else 'O')


FAMILIES = {
    'thirteen': [tw1, tw2, tw3, tw4, tw5, tw6, tw7, tw8, tw9, tw10],
    'games100': [g1, g2, g3, g4, g5, g6, g7, g8, g9, g10],
    'points1k': [w1, w2, w3, w4, w5, w6, w7, w8, w9, w10],
}


def render(out_dir):
    for name, fns in FAMILIES.items():
        sheet = Image.new('RGBA', (S * FRAMES, S * len(fns)), (0, 0, 0, 0))
        for row, fn in enumerate(fns):
            for f in range(FRAMES):
                c = C()
                fn(c, f)
                for (x, y), col in c.p.items():
                    sheet.putpixel((f * S + x, row * S + y), PAL[col] + (255,))
        sheet.save(f'{out_dir}/{name}.png')
        sheet.resize((sheet.width * 4, sheet.height * 4), Image.NEAREST).save(f'{out_dir}/{name}_x4.png')


if __name__ == '__main__':
    render(sys.argv[1])
