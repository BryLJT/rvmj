"""Round 2 badges: Thirteen Wonders 6-10 (16 frames), the calendar ladder, the treasure ladder."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402
import sprites as sp  # noqa: E402
from sprites import C, S, PAL, FONT  # noqa: E402

FONT.update({
    'E': ['111', '100', '111', '100', '111'], 'S': ['111', '100', '111', '001', '111'],
    'W': ['10001', '10001', '10101', '10101', '01010'], 'N': ['1001', '1101', '1011', '1001', '1001'],
    '.': ['0', '0', '0', '0', '1'],
})


def text(c, s, x, y, col, k=1):
    cx = x
    for ch in s:
        g = FONT[ch]
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '1':
                    c.rect(cx + i * k, y + j * k, k, k, col)
        cx += (len(g[0]) + 1) * k


def text_w(s, k=1):
    return sum((len(FONT[ch][0]) + 1) * k for ch in s) - k


def glyph(c, rows, x, y, col):
    for j, row in enumerate(rows):
        for i, b in enumerate(row):
            if b == '#':
                c.px(x + i, y + j, col)


SHI = ['....#....', '....#....', '....#....', '#########', '....#....', '....#....', '....#....', '....#....', '....#....']
SAN = ['.#######.', '.........', '.........', '..#####..', '.........', '.........', '.........', '#########', '.........']
YAO = ['...##....', '..##..#..', '.##..##..', '..####...', '...##..#.', '..##...##', '.########', '........#', '.........']
JIU = ['..#....', '######.', '..#..#.', '..#..#.', '.#...#.', '#....##', '.......']


# ---- 13 tile faces of 十三幺, each drawn inside a 16x18 face at (x, y) ----
def f_dot1(c, x, y):
    c.disc(x + 7.5, y + 8.5, 6, 'B')
    c.disc(x + 7.5, y + 8.5, 4, 'W')
    c.disc(x + 7.5, y + 8.5, 2, 'R')


def f_dot9(c, x, y):
    cols = ['B', 'R', 'G']
    for r in range(3):
        for k in range(3):
            c.disc(x + 3 + k * 5, y + 3 + r * 6, 1.6, cols[r])


def f_bam1(c, x, y):
    c.rect(x + 7, y + 6, 2, 10, 'G')
    c.rect(x + 5, y + 3, 6, 4, 'G')
    c.px(x + 6, y + 4, 'R')
    c.rect(x + 9, y + 2, 2, 2, 'R')
    c.rect(x + 4, y + 7, 2, 3, 'L')


def f_bam9(c, x, y):
    for r in range(3):
        for k in range(3):
            c.rect(x + 2 + k * 5, y + 1 + r * 6, 2, 5, 'R' if k == 1 else 'G')


def f_wan(numeral):
    def draw(c, x, y):
        if numeral == 1:
            c.rect(x + 3, y + 3, 10, 2, 'K')
        else:
            glyph(c, JIU, x + 4, y + 1, 'K')
        c.rect(x + 3, y + 9, 10, 7, 'R')
        c.rect(x + 5, y + 11, 2, 2, 'W')
        c.rect(x + 9, y + 11, 2, 2, 'W')
        c.rect(x + 7, y + 9, 2, 7, 'R')
        c.rect(x + 4, y + 14, 8, 1, 'W')
    return draw


def f_wind(letter):
    def draw(c, x, y):
        text(c, letter, x + 8 - text_w(letter, 2) // 2, y + 4, 'K', 2)
    return draw


def f_zhong(c, x, y):
    c.rect(x + 3, y + 5, 10, 7, 'R')
    c.rect(x + 5, y + 7, 6, 3, 'W')
    c.rect(x + 7, y + 2, 2, 14, 'R')


def f_fa(c, x, y):
    c.rect(x + 3, y + 3, 4, 2, 'G')
    c.rect(x + 9, y + 3, 4, 2, 'G')
    c.rect(x + 7, y + 5, 2, 11, 'G')
    c.rect(x + 3, y + 8, 10, 2, 'G')
    c.line(x + 3, y + 15, x + 6, y + 11, 'G')
    c.line(x + 12, y + 15, x + 9, y + 11, 'G')


def f_bai(c, x, y):
    c.rect(x + 3, y + 3, 10, 12, 'B')
    c.rect(x + 5, y + 5, 6, 8, 'W')


FACES = [f_dot1, f_dot9, f_bam1, f_bam9, f_wan(1), f_wan(9), f_wind('E'), f_wind('S'), f_wind('W'), f_wind('N'), f_zhong, f_fa, f_bai]


def big_tile(c, x, y, face):
    c.box(x, y, 18, 23, 'W')
    c.rect(x + 1, y + 20, 16, 2, 'G')
    face(c, x + 1, y + 1)


# ---- Thirteen Wonders, new 6-10 (16 frames) ----
def n6(c, f):  # roll call: one tile shows each of the 13 faces in turn
    face = FACES[min(f, 12)]
    big_tile(c, 7, 1, face)
    for i in range(13):
        c.px(3 + i * 2, 28, 'Y' if i <= min(f, 12) else 'S')
        c.px(3 + i * 2, 29, 'Y' if i <= min(f, 12) else 'S')
    if f >= 13:
        c.sparkle(27, 4, [2, 1, 2][f - 13])
        c.sparkle(4, 20, [1, 2, 1][f - 13])


def n7(c, f):  # the characters 十三幺 light up one by one
    c.box(0, 4, 32, 15, 'r')
    cols = []
    for i in range(3):
        lit = f >= 2 + i * 3
        cols.append('y' if lit else 'o')
    glyph(c, SHI, 1, 7, cols[0])
    glyph(c, SAN, 11, 7, cols[1])
    glyph(c, YAO, 21, 7, cols[2])
    for i in range(5):
        x = 3 + i * 6
        c.box(x, 22, 5, 8, 'W')
        c.rect(x + 1, 28, 3, 1, 'G')
        c.rect(x + 2, 24, 1, 2, sp.THIRTEEN[(i * 3) % 13])
    if f >= 11:
        c.sparkle(29, 2, [1, 2, 1, 2, 1][f - 11])


def n8(c, f):  # compass of the four winds, the three dragons at the centre
    c.disc(16, 16, 15, 'N')
    c.ring(16, 16, 14, 'S')
    for ang, letter in ((-90, 'N'), (0, 'E'), (90, 'S'), (180, 'W')):
        a = math.radians(ang)
        x, y = 16 + 10 * math.cos(a), 16 + 10 * math.sin(a)
        text(c, letter, round(x) - text_w(letter) // 2, round(y) - 2, 'W')
    a = f * (2 * math.pi / 16)
    for k, col in enumerate(('R', 'G', 'B')):
        b = a + k * 2 * math.pi / 3
        x, y = 16 + 4 * math.cos(b), 16 + 4 * math.sin(b)
        c.box(round(x) - 2, round(y) - 2, 4, 5, 'W')
        c.rect(round(x) - 1, round(y) - 1, 2, 2, col)
    c.px(16, 2, 'y' if f % 4 < 2 else 'O')


def n9(c, f):  # lightning strikes a tile
    flash = f in (4, 5, 12)
    if flash:
        c.rect(0, 0, 32, 32, 'y' if f == 4 else 'v')
    c.rect(6, 1, 20, 4, 'S')
    c.rect(3, 2, 26, 3, 'S')
    c.rect(8, 1, 6, 1, 'W')
    c.rect(3, 5, 26, 1, 's')
    if f in (3, 4, 5, 11, 12):
        pts = [(18, 6), (13, 10), (18, 10), (14, 14)]
        for a, b in zip(pts, pts[1:]):
            c.line(a[0], a[1], b[0], b[1], 'Y')
            c.line(a[0] + 1, a[1], b[0] + 1, b[1], 'y')
    jolt = 1 if f in (5, 6, 13) else 0
    c.box(9, 14 + jolt, 14, 17, 'W')
    c.rect(10, 28 + jolt, 12, 2, 'G')
    text(c, '13', 11, 18 + jolt, 'R', 1) if False else None
    c.rect(12, 18 + jolt, 2, 7, 'R')
    text(c, '3', 15, 17 + jolt, 'R', 2) if False else None
    c.rect(15, 18 + jolt, 5, 1, 'R'); c.rect(19, 18 + jolt, 1, 7, 'R'); c.rect(16, 21 + jolt, 3, 1, 'R'); c.rect(15, 24 + jolt, 5, 1, 'R')
    if f in (5, 6, 13):
        c.sparkle(6, 22, 1, 'y')
        c.sparkle(26, 20, 1, 'y')


def tri(c, p, col):
    (x0, y0), (x1, y1), (x2, y2) = p
    for y in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
        for x in range(min(x0, x1, x2), max(x0, x1, x2) + 1):
            d1 = (x - x1) * (y0 - y1) - (x0 - x1) * (y - y1)
            d2 = (x - x2) * (y1 - y2) - (x1 - x2) * (y - y2)
            d3 = (x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)
            neg = d1 < 0 or d2 < 0 or d3 < 0
            pos = d1 > 0 or d2 > 0 or d3 > 0
            if not (neg and pos):
                c.px(x, y, col)


def n10(c, f):  # a tile with flapping pixel wings
    flap = [-5, -3, 0, 3, 5, 3, 0, -3][f % 8]
    by = [0, 0, 1, 1, 1, 0, 0, -1][f % 8]
    for side in (-1, 1):
        sx = 16 + side * 6
        tri(c, [(sx, 9 + by), (sx, 17 + by), (16 + side * 15, 9 + flap + by)], 'W')
        for k in range(1, 3):
            c.line(sx, 11 + k * 2 + by, 16 + side * (15 - k * 3), 9 + flap + by + k * 2, 'S')
    c.box(10, 6 + by, 12, 16, 'W')
    c.rect(11, 19 + by, 10, 2, 'G')
    c.rect(13, 9 + by, 6, 4, 'R')
    c.rect(15, 8 + by, 2, 9, 'R')
    c.rect(14, 10 + by, 4, 1, 'W')
    c.outline()
    c.sparkle(16, 27, 1 if f % 4 == 0 else 0, 'y')


# ---- the calendar ladder: 49->50, 99->100, 149->150, 199->200 ----
def calendar(before, after):
    """16 frames: hold the old page, lift it from the bottom to show the new page, then flash."""
    lifts = [0, 0, 0, 0, 2, 4, 7, 10, 13, 15, 17, 17, 17, 17, 17, 17]

    def page(c, s, col):
        c.rect(3, 12, 26, 17, 'W')
        w = text_w(s, 2)
        text(c, s, 16 - w // 2, 15, col, 2)

    def draw(c, f):
        c.box(2, 6, 28, 24, 'W')
        c.rect(3, 7, 26, 5, 'R')
        for x in (9, 21):
            c.rect(x, 3, 2, 6, 'S')
        lift = lifts[f]
        done = lift >= 17
        page(c, after, ('R' if f in (11, 13) else 'K') if done else 'K')
        if not done:
            old = C()
            page(old, before, 's')
            edge = 29 - lift
            for (x, y), col in old.p.items():
                if y < edge:
                    c.px(x, y, 'v' if col == 'W' else col)
            if lift:
                band = min(2, edge - 12)
                c.rect(3, edge - band, 26, band, 'w')
                c.rect(3, edge, 26, 1, 'S')
        if done:
            c.sparkle(28, 27, [0, 2, 1, 2, 1, 0][f - 10] if f >= 10 else 0)
    return draw


# ---- the treasure ladder ----
def coin(c, x, y, shine=False):
    c.rect(x + 1, y, 6, 3, 'Y')
    c.rect(x, y + 1, 8, 1, 'Y')
    c.rect(x + 1, y + 3, 6, 1, 'o')
    c.rect(x + 2, y, 4, 1, 'W' if shine else 'y')


def t500(c, f):  # a few coins: one big coin face-on, two small stacks
    for i in range(3):
        coin(c, 2, 26 - i * 3, shine=(f == i))
    for i in range(2):
        coin(c, 22, 26 - i * 3, shine=(f == 3 + i))
    c.disc(16, 20, 8, 'Y')
    for x in range(8, 25):          # shading: light top-left, dark bottom-right
        for y in range(12, 29):
            d = (x - 16) ** 2 + (y - 20) ** 2
            if 49 <= d <= 64.5:
                c.px(x, y, 'y' if (x - 16) + (y - 20) < 0 else 'o')
    c.ring(16, 20, 5, 'o')
    c.rect(15, 17, 3, 7, 'o')         # centred emboss, 3 wide on column 16
    c.rect(15, 17, 1, 7, 'y')
    glint = 'W' if f in (5, 6) else 'y'
    c.px(11, 15, glint)
    c.px(12, 14, glint)
    c.outline()
    w = text_w('500')
    text(c, '500', 16 - w // 2, 3, 'y')
    c.sparkle(25, 12, [0, 0, 0, 0, 0, 1, 2, 1][f])


def t1k(c, f):  # the gold bar pile (from round 1, number 2)
    sp.w2(c, f)


def t15k(c, f):  # a bag of gold with coins spilling
    by = [0, -1, -2, -1, 0, 0, 0, 0][f]
    c.disc(15, 21 + by, 9, 'T')
    c.rect(11, 9 + by, 8, 4, 'T')
    c.rect(10, 12 + by, 10, 2, 't')
    c.rect(9, 7 + by, 12, 3, 'Y')
    c.rect(11, 6 + by, 3, 1, 'y')
    c.outline()
    coin(c, 22, 26)
    coin(c, 24, 23)
    drop = [0, 0, 2, 4, 6, 8, 0, 0][f]
    if drop:
        c.rect(22, 10 + drop, 4, 2, 'Y')
    w = text_w('1.5K')
    text(c, '1.5K', 15 - w // 2, 19 + by, 'y')


def t2k(c, f):  # the crown with a big 2K, gems on the band
    c.rect(5, 13, 23, 12, 'Y')
    for x in (5, 15, 25):
        c.rect(x, 6, 3, 7, 'Y')
    for x in (10, 20):
        c.rect(x, 9, 3, 4, 'Y')
    c.rect(5, 25, 23, 3, 'o')
    for x, col in ((7, 'R'), (15, 'B'), (23, 'G')):
        c.rect(x, 25, 3, 2, col)
    c.outline()
    # big 2K: each glyph 6 wide at double size, a 1 px gap, 13 wide in all, centred on column 16
    text(c, '2', 10, 14, 'r', 2)
    text(c, 'K', 17, 14, 'r', 2)
    g = [(6, 7), (16, 7), (26, 7), None, None, None, (16, 7), None][f]
    if g:
        c.sparkle(g[0], g[1] - 3, 2)


def sheet(fns, frames, path):
    img = Image.new('RGBA', (S * frames, S * len(fns)), (0, 0, 0, 0))
    for row, fn in enumerate(fns):
        for f in range(frames):
            c = C()
            fn(c, f)
            for (x, y), col in c.p.items():
                img.putpixel((f * S + x, row * S + y), PAL[col] + (255,))
    img.save(path)
    img.resize((img.width * 4, img.height * 4), Image.NEAREST).save(path.replace('.png', '_x4.png'))


if __name__ == '__main__':
    out = sys.argv[1]
    old = [sp.tw1, sp.tw2, sp.tw3, sp.tw4, sp.tw5]
    thirteen = [(lambda fn: (lambda c, f: fn(c, f % 8)))(fn) for fn in old] + [n6, n7, n8, n9, n10]
    sheet(thirteen, 16, f'{out}/thirteen2.png')
    sheet([calendar('49', '50'), calendar('99', '100'), calendar('149', '150'), calendar('199', '200')], 16, f'{out}/calendar.png')
    sheet([t500, t1k, t15k, t2k], 8, f'{out}/treasure.png')
