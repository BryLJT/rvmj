"""Badge options for the 6 RARE hands, 15 separate ideas each, 16 frames.

Small Three Dragons, Pure Suit, Kong on Kong, Robbing the Kong, Last Tile Catch, Last Discard Catch.
Run:  python3 -I tools/others_rare.py <out_dir>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import (C, t, big, glyph, digit, water, ground, glint, lerp, arc, clamp01, tri, face, htile)  # noqa: E402

X3 = [5, 12, 19]
X4 = [2, 9, 16, 23]
DR = ['Z', 'F', 'B']
XIAO = ['....#....', '....#....', '.#..#..#.', '.#..#..#.', '#...#...#', '#...#...#', '....#....', '...##....',
        '.........']
SAN = s2.SAN
YUAN = ['.#######.', '.........', '#########', '...#.#...', '...#.#...', '..#..#...', '..#..#..#', '.#...#..#',
        '#....####']


# ======================= SMALL THREE DRAGONS 小三元 =======================
def st1_blocks(c, f):  # toy blocks stack up: 中 and 發 full size, then a small 白 block on top
    ground(c, 30, 'o', 'o')
    if f >= 0:
        y = 18 if f >= 2 else [6, 12][f]
        c.box(9, y, 13, 12, 'R'); face(c, 'Z', 13, y + 3, 2, 'W') if False else s2.glyph(c, ['#'], 0, 0, None) if False else None
        c.rect(14, y + 3, 3, 6, 'W')
    if f >= 4:
        y = 6 if f >= 6 else [-6, 0][f - 4]
        c.box(9, y, 13, 12, 'G')
        c.rect(12, y + 3, 7, 1, 'W'); c.rect(15, y + 3, 1, 6, 'W'); c.rect(12, y + 7, 7, 1, 'W')
    if f >= 8:
        y = -1 if f >= 10 else [-12, -6][f - 8]
        c.box(12, y, 7, 7, 'W', edge='B')
        c.rect(14, y + 2, 3, 3, 'B')
    if f >= 12:
        glint(c, f, (5, 6), (26, 8))


def st2_popsicle(c, f):  # a red, green and white ice pop; someone bites the white end, leaving it small
    c.rect(14, 24, 3, 8, 'T')
    c.rect(10, 16, 11, 8, 'R')
    c.rect(10, 9, 11, 7, 'G')
    bite = min(max(f - 6, 0), 3)
    c.rect(10, 2 + bite * 2, 11, 7 - bite * 2, 'W')
    if bite:
        for x in range(10, 21, 3):
            c.px(x, 2 + bite * 2, None) if False else c.rect(x, 2 + bite * 2, 2, 1, 'v')
    c.rect(10, 9, 1, 15, 'L') if False else c.rect(11, 3 + bite * 2, 1, 20 - bite * 2, 'W')
    if f >= 12:
        glint(c, f, (26, 6))


def st3_tops(c, f):  # three spinning tops: red and green spin steady, the small white one wobbles
    ground(c, 29, 's', 'S')
    for i, (cx, h, col) in enumerate(((5, 10, 'R'), (15, 10, 'G'), (25, 6, 'W'))):
        lean = 0 if i < 2 else [-1, 0, 1, 0][f % 4]
        top = 28 - h
        for j in range(h):
            w = (h - abs(j - h // 3) * 2) if j < h // 3 else max(1, (h - j) * 2 // 1 // 2)
            w = max(1, min(9 if i < 2 else 5, w))
            w -= (w + 1) % 2
            c.rect(cx - w // 2 + (lean if j < h // 2 else 0), top + j, w, 1, col)
        c.rect(cx + lean, top - 2, 1, 2, 'o')
        stripe = (f + i) % 3
        c.px(cx - 2 + stripe * 2 + lean, top + h // 3, 'Y' if i < 2 else 'B')


def st4_egg(c, f):  # a speckled egg cracks and a baby dragon pokes its head out
    for dy in range(-9, 10):
        for dx in range(-7, 8):
            if (dx / 7) ** 2 + ((dy + (1 if dy < 0 else 0)) / 10) ** 2 <= 1:
                c.px(15 + dx, 19 + dy, 'v')
    for (x, y) in ((11, 15), (18, 21), (13, 25), (19, 13)):
        c.px(x, y, 'G')
    shake = [0, 1, 0, -1][f % 4] if f < 6 else 0
    if 3 <= f < 8:
        c.line(9 + shake, 16, 12, 18, 'K'); c.line(12, 18, 15, 15, 'K'); c.line(15, 15, 18, 18, 'K'); c.line(18, 18, 21, 16, 'K')
    if f >= 8:
        for x in range(8, 23):
            for y in range(4, 17):
                c.p.pop((x, y), None)
        up = min(f - 8, 3)
        c.rect(12, 12 - up, 7, 6, 'R')
        c.px(14, 13 - up, 'W'); c.px(17, 13 - up, 'W')
        c.px(13, 10 - up, 'Y'); c.px(17, 10 - up, 'Y')
        c.line(8, 17, 11, 15, 'K'); c.line(11, 15, 14, 17, 'K'); c.line(17, 17, 20, 15, 'K'); c.line(20, 15, 22, 17, 'K')


def st5_baby_puff(c, f):  # a baby dragon puffs three little smoke rings: red, green, then a small white one
    c.rect(2, 18, 9, 9, 'L'); c.rect(9, 16, 6, 6, 'L'); c.px(12, 17, 'K')
    c.rect(4, 27, 2, 3, 'L'); c.rect(8, 27, 2, 3, 'L'); c.px(1, 22, 'L')
    for i, (col, r) in enumerate((('R', 3), ('G', 3), ('W', 2))):
        u = f - 4 * i
        if u < 0:
            continue
        x = 17 + min(u, 6) * 1.5 + i * 0
        y = 18 - min(u, 6) * 2 - i
        c.ring(round(x), round(y), r, col)
    c.rect(15, 19, 1, 1, 'o' if f % 4 == 0 else 'L')


def st6_cupcakes(c, f):  # three cupcakes with red, green and white icing; candles light; the white one is small
    for i, (x, col, small) in enumerate(((1, 'R', 0), (11, 'G', 0), (21, 'W', 1))):
        h = 6 if not small else 4
        c.rect(x + 1, 30 - h, 7 if not small else 7, h, 'o')
        for k in range(x + 1, x + 8, 2):
            c.rect(k, 30 - h, 1, h, 't')
        top = 30 - h - 4
        c.rect(x, top, 9, 4, col)
        c.rect(x + 1, top - 1, 7, 1, col)
        c.rect(x + 4, top - 4, 1, 3, 'S')
        if f >= 2 + 4 * i:
            c.rect(x + 4, top - 6, 1, 2, 'O' if f % 2 else 'y')


def st7_sushi(c, f):  # three sushi on a plate: red tuna, green cucumber and a half-eaten white one
    c.rect(1, 22, 29, 3, 'W'); c.rect(3, 25, 25, 1, 'w')
    for i, (x, col) in enumerate(((3, 'R'), (12, 'G'), (21, 'v'))):
        if f < 3 * i:
            continue
        drop = max(0, 2 - (f - 3 * i)) * 4
        w = 7 if i < 2 else (7 if f < 10 else 4)
        c.rect(x, 14 - drop, w, 8, 'K')
        c.rect(x + 1, 15 - drop, w - 2, 6, 'W')
        c.rect(x + 2, 16 - drop, max(w - 4, 1), 4, col)
    if f >= 12:
        glint(c, f, (27, 6))


def st8_nesting(c, f):  # nesting dolls: a red 中 doll opens to a green 發 doll, then a little white 白 one
    stage = min(f // 5, 2)
    if stage == 0:
        sizes, cols = [(15, 9)], ['R']
    elif stage == 1:
        sizes, cols = [(15, 9), (15, 7)], ['R', 'G']
    else:
        sizes, cols = [(15, 9), (15, 7), (15, 5)], ['R', 'G', 'W']
    spread = [0, 0, -10, 10]
    for k, ((cx, r), col) in enumerate(zip(sizes, cols)):
        x = cx + ([0, -10, 10][k] if stage == 2 else ([0, -9][k] if stage == 1 else 0))
        hy = 24 - r
        c.disc(x, 24, r * 0.75, col)
        c.disc(x, hy, r * 0.5, col)
        c.disc(x, hy, max(r * 0.5 - 1.5, 1), 'v')
        c.px(x - 1, hy, 'K'); c.px(x + 1, hy, 'K')
    del spread
    c.rect(1, 31, 29, 1, 'o')


def st9_notes(c, f):  # music notes on a staff: a red note, a green note, then a short white one
    for k in range(5):
        c.rect(0, 9 + k * 4, 31, 1, 's')
    for i, (x, y, col, short) in enumerate(((5, 21, 'R', 0), (14, 17, 'G', 0), (24, 13, 'W', 1))):
        if f < 1 + 4 * i:
            continue
        c.rect(x - 1, y, 4, 3, col)
        c.rect(x + 2, y - (11 if not short else 6), 1, 11 if not short else 6, col)
        if not short:
            c.rect(x + 3, y - 11, 2, 1, col); c.px(x + 4, y - 10, col)
        bounce = 1 if f == 1 + 4 * i else 0
        if bounce:
            c.sparkle(x + 1, y - 13, 1, 'y')


def st10_ice_cream(c, f):  # an ice-cream cone gets a red scoop, a green scoop, then a small white one
    tri(c, [(9, 18), (21, 18), (15, 31)], 'T')
    for k in range(10, 21, 3):
        c.line(k, 18, 15, 30, 'o')
    for i, (y, r, col) in enumerate(((15, 6, 'R'), (8, 5, 'G'), (2, 3, 'W'))):
        if f < 4 * i:
            continue
        drop = max(0, 3 - (f - 4 * i)) * 3
        c.disc(15, y - drop, r, col)
    if f >= 12:
        c.px(15, -1 + 0, 'R')
        glint(c, f, (26, 4))


def st11_seesaw(c, f):  # a seesaw: 中 and 發 on one side, a small 白 pair on the other, and it balances
    tilt = [4, 3, 2, 1, 0, 0, 0, 0][min(f, 7)] if f < 12 else 0
    tri(c, [(13, 30), (18, 30), (15, 24)], 'S')
    c.line(1, 23 - tilt, 29, 23 + tilt, 'o')
    c.line(1, 24 - tilt, 29, 24 + tilt, 't')
    t(c, 2, 12 - tilt, 'Z')
    t(c, 9, 13 - tilt // 2, 'F')
    t(c, 22, 13 + tilt, 'B', edge='Y' if f >= 8 and f % 2 else 'K')


def st12_crane(c, f):  # a building crane lowers 中, then 發, then a small 白 onto a stack
    c.rect(2, 2, 2, 29, 'Y'); c.rect(2, 2, 27, 2, 'Y')
    for x in range(4, 28, 3):
        c.line(x, 2, x + 2, 3, 'o')
    piece = min(f // 5, 2)
    u = (f % 5) / 4 if f < 15 else 1
    stack = [(DR[k]) for k in range(piece)]
    for k, code in enumerate(stack):
        t(c, 17, 21 - k * 10, code)
    if f < 15:
        code = DR[piece]
        ty = round(lerp(4, 21 - piece * 10, u))
        c.rect(20, 4, 1, ty - 4, 'S')
        if piece < 2:
            t(c, 17, ty, code)
        else:
            c.box(18, ty, 5, 6, 'W', edge='B')
    c.rect(1, 31, 29, 1, 'S')


def st13_gumballs(c, f):  # gumballs roll down a zigzag chute: red, green, then a small white one
    c.line(2, 6, 26, 12, 'S'); c.line(28, 15, 4, 21, 'S'); c.line(2, 24, 26, 29, 'S')
    for i, (col, r) in enumerate((('R', 2), ('G', 2), ('W', 1.5))):
        u = (f - 3 * i) / 9
        if u < 0:
            continue
        u = min(u, 1)
        pts = [(3, 3), (25, 9), (5, 18), (25, 26)]
        seg = min(int(u * 3), 2)
        v = u * 3 - seg
        x, y = lerp(pts[seg][0], pts[seg + 1][0], v), lerp(pts[seg][1], pts[seg + 1][1], v)
        if u >= 1:
            x, y = 22 - i * 5, 27
        c.disc(round(x), round(y), r, col)


def st14_scales(c, f):  # three dragon scales drift down like leaves and land: red, green and a small white one
    for i, (col, r, lx) in enumerate((('R', 4, 6), ('G', 4, 15), ('W', 2.5, 24))):
        u = clamp01((f - 3 * i) / 7)
        x = lx + 4 * math.sin(u * 3 * math.pi)
        y = lerp(-4, 25, u)
        c.disc(round(x), round(y), r, col)
        c.disc(round(x), round(y) + 1, max(r - 2, 0.6), {'R': 'r', 'G': 'g', 'W': 'w'}[col])
    ground(c, 30, 'g', 'G')


def st15_sign(c, f):  # a little wooden sign is hammered into the ground; 小三元 lights on it
    down = [8, 5, 3, 1, 0][min(f // 2, 4)]
    c.rect(14, 22 + 0, 3, 8, 'T')
    c.box(0, 9 - down, 31, 13, 'T', edge='t')
    for i, g in enumerate((XIAO, SAN, YUAN)):
        glyph(c, g, 1 + i * 10, 11 - down, 'Y' if f >= 9 + i * 2 else 'o')
    if f < 9:
        hx = 18 if f % 2 == 0 else 20
        c.rect(hx, 0, 7, 3, 'S'); c.rect(hx + 3, 3, 1, 4, 'o')
    ground(c, 30, 't', 'G')


# ======================= PURE SUIT 清一色 =======================
def ps1_swatches(c, f):  # a fan of paint-swatch cards opens, and every card is a shade of the same blue
    open_ = min(f, 8) / 8
    shades = ['b', 'B', 'C', 'B', 'b']
    for k in [0, 4, 1, 3, 2]:
        a = math.radians(-90 + (k - 2) * 20 * open_)
        for r in range(3, 27):
            for w in (-2, -1, 0, 1, 2):
                x, y = 15 + r * math.cos(a) - w * math.sin(a), 29 + r * math.sin(a) + w * math.cos(a)
                edge = abs(w) == 2 or r == 26
                c.px(round(x), round(y), 'K' if edge else ('W' if 20 <= r <= 21 else shades[k]))
    c.disc(15, 29, 1.5, 'S')
    if f >= 10:
        glint(c, f, (28, 4), (3, 4))


def ps2_clear_pond(c, f):  # a pond so clear you can see the dot tiles lying on the bottom
    c.rect(0, 8, 31, 24, 'C')
    for x in range(31):
        c.px(x, 8 + (1 if (x + f) % 8 < 4 else 0), 'W')
    for i, n in enumerate((2, 5, 8)):
        t(c, 4 + i * 9, 18 + (i % 2) * 2, 'd', n)
    for k in range(3):
        y = 12 + k * 5 + (f // 2) % 2
        c.rect(6 + k * 8 + (f % 4), y, 3, 1, 'W')


def ps3_roller(c, f):  # a paint roller rolls blue over a wall of tiles, all one suit
    for i, x in enumerate(X4):
        for j in range(2):
            t(c, x, 9 + j * 11, 'd', 2 + i + j * 4)
    y = min(f, 11) * 2 + 4
    c.rect(1, 7, 29, y - 7, 'B') if False else None
    for yy in range(8, min(y, 31)):
        for xx in range(1, 30):
            if c.p.get((xx, yy)) == 'W':
                c.px(xx, yy, 'C')
    c.rect(1, y, 29, 3, 'B'); c.rect(1, y, 29, 1, 'C')
    c.rect(15, max(y - 7, 0), 1, 7, 'S'); c.rect(14, max(y - 9, 0), 3, 2, 'o')


def ps4_sorter(c, f):  # a sorting chute: mixed tiles fall in, only the blue dot tiles come out the bottom
    c.line(3, 2, 12, 14, 'S'); c.line(27, 2, 18, 14, 'S')
    c.rect(12, 14, 1, 6, 'S'); c.rect(18, 14, 1, 6, 'S')
    seq = [('d', 3), ('b', 4), ('d', 6), ('c', 2), ('d', 9)]
    for k, (s, n) in enumerate(seq):
        u = f - k * 3
        if u < 0 or u > 5:
            continue
        if s == 'd':
            y = [0, 4, 9, 14, 19, 22][u]
            t(c, 12, y, 'd', n)
        else:
            x = 12 + [0, 3, 8, 13, 18, 22][u]
            y = [0, 4, 6, 7, 6, 3][u]
            t(c, min(x, 24), y, s, n)
    c.rect(4, 30, 23, 1, 'S')


def ps5_sieve(c, f):  # a sieve shakes; other tiles fall through and only the dot tiles stay
    sh = [0, 1, 0, -1][f % 4] if f < 12 else 0
    c.rect(2 + sh, 14, 27, 2, 'S')
    for x in range(3, 28, 2):
        c.px(x + sh, 16, 's')
    c.rect(1 + sh, 10, 1, 6, 'S'); c.rect(29 + sh, 10, 1, 6, 'S')
    for i, x in enumerate(X4):
        t(c, x + sh, 4, 'd', 3 + i * 2)
    for k in range(3):
        y = 17 + ((f * 3 + k * 7) % 14)
        if f < 12:
            c.rect(5 + k * 9, y, 3, 4, 'G' if k % 2 else 'R')
    if f >= 12:
        glint(c, f, (15, 25))


def ps6_tile_fan(c, f):  # a hand of tiles fans open: every one of them is a dot tile
    spread = min(f, 8) / 8
    for k in range(7):
        a = (k - 3) * 0.28 * spread
        x = 15 + math.sin(a) * 14 - 3
        y = 28 - math.cos(a) * 14 - 6
        t(c, round(x), round(y), 'd', k + 2, edge='Y' if f >= 12 and f % 2 else 'K')
    c.disc(15, 29, 2, 'T')


def ps7_waterfall(c, f):  # a waterfall pours dot tiles into a pool
    c.rect(0, 0, 8, 32, 's')
    c.rect(8, 0, 8, 26, 'C')
    for y in range(0, 26, 3):
        c.px(9 + (y + f) % 6, y, 'W')
    water(c, 26, f, 'B', 'C')
    for k in range(3):
        y = (f * 3 + k * 10) % 30 - 6
        x = 14 + k * 5 if y > 20 else 9 + k
        t(c, min(x, 24), y, 'd', 3 + k * 3)


def ps8_chameleon(c, f):  # a chameleon on a branch turns blue all over to match its tile
    col = 'G' if f < 4 else ('C' if f < 8 else 'B')
    c.line(0, 24, 30, 22, 'o'); c.line(0, 25, 30, 23, 't')
    c.disc(13, 18, 6, col)
    c.rect(17, 14, 6, 6, col)
    c.disc(20, 16, 1.5, 'W'); c.px(21, 16, 'K')
    c.rect(5, 18, 3, 2, col); c.ring(5, 15, 2, col)
    for x in (10, 16):
        c.rect(x, 23, 2, 2, col)
    t(c, 23, 2, 'd', 7, edge='Y' if f >= 10 and f % 2 == 0 else 'K')
    if f >= 6:
        for k in range(min(f - 5, 4)):
            c.px(9 + k * 3, 15 + (k % 2), 'b')


def ps9_dominoes(c, f):  # a row of dot tiles falls like dominoes, one knocking over the next
    ground(c, 29, 's', 'S')
    for k in range(5):
        x = 2 + k * 6
        fallen = f >= 2 + k * 2
        if not fallen:
            t(c, x, 19, 'd', k + 3)
        else:
            c.rect(x, 25, 10, 4, 'K')
            c.rect(x + 1, 26, 8, 2, 'W')
            for d in range(min(k + 3, 4)):
                c.px(x + 2 + d * 2, 26, 'B')
    if f >= 13:
        glint(c, f, (27, 6))


def ps10_ink_drop(c, f):  # a drop of blue ink falls into a glass of water and spreads until it is all one colour
    c.rect(6, 6, 1, 25, 'S'); c.rect(24, 6, 1, 25, 'S'); c.rect(6, 30, 19, 1, 'S')
    c.rect(7, 10, 17, 20, 'C')
    if f < 3:
        c.rect(15, 1 + f * 3, 1, 2, 'B')
    else:
        r = min((f - 3) * 2, 14)
        for x in range(7, 24):
            for y in range(10, 30):
                if (x - 15) ** 2 + (y - 13) ** 2 * 0.6 <= r * r:
                    c.px(x, y, 'B' if (x - 15) ** 2 + (y - 13) ** 2 * 0.6 > (r - 3) ** 2 else 'b')
    if f >= 13:
        glint(c, f, (27, 4))


def ps11_jigsaw(c, f):  # a blue jigsaw puzzle fills in piece by piece
    order = [(0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)]
    for k, (i, j) in enumerate(order):
        x, y = 2 + i * 9, 2 + j * 9
        if f >= k + 1:
            c.rect(x, y, 9, 9, 'B' if (i + j) % 2 else 'b')
            if i < 2:
                c.rect(x + 9, y + 3, 1, 3, 'B' if (i + j) % 2 else 'b')
        else:
            c.rect(x, y, 9, 1, 's'); c.rect(x, y, 1, 9, 's')
    if f >= 10:
        c.disc(15, 15, 2.5, 'W')
        c.px(15, 15, 'B')
        glint(c, f, (28, 29))


def ps12_crayon(c, f):  # a blue crayon colours in the dots of a big tile, one after another
    big(c, 9, 7, 'd', 5)
    n = min(f // 2 + 1, 5)
    from kit import DOTS
    for k, (dx, dy) in enumerate(DOTS[5]):
        if k >= n:
            c.rect(11 + dx * 2, 8 + dy * 2, 2, 2, 'w')
    tx, ty = (11 + DOTS[5][min(n - 1, 4)][0] * 2, 8 + DOTS[5][min(n - 1, 4)][1] * 2)
    if f < 11:
        c.line(tx + 1, ty - 1, tx + 7, ty - 7, 'B')
        c.line(tx + 2, ty - 1, tx + 8, ty - 7, 'b')
        c.px(tx, ty, 'B')
    else:
        glint(c, f, (4, 4), (27, 27))


def ps13_ice_drink(c, f):  # tile-shaped ice cubes clink into a tall blue drink
    c.rect(8, 6, 1, 25, 'W'); c.rect(22, 6, 1, 25, 'W'); c.rect(8, 30, 15, 1, 'W')
    c.rect(9, 10, 13, 20, 'B')
    for k in range(3):
        u = f - k * 4
        if u < 0:
            continue
        y = min(-6 + u * 5, 12 + k * 5)
        c.rect(10 + k * 4, y, 5, 5, 'C'); c.px(11 + k * 4, y + 1, 'W')
        if 0 < u < 3:
            c.px(9 + k * 4, 9, 'W'); c.px(16 + k * 4, 8, 'W')
    c.rect(19, 0, 1, 12, 'R')


def ps14_fill_bucket(c, f):  # a computer paint-bucket cursor clicks three tile outlines and fills each with blue
    for i, x in enumerate(X3):
        filled = f >= 3 + 4 * i
        c.box(x, 13, 7, 10, 'B' if filled else 'v', edge='K')
        if filled:
            c.rect(x + 2, 15, 3, 3, 'C')
    i = min(f // 4, 2)
    cx, cy = X3[i] + 5, 18
    if f < 13:
        tri(c, [(cx, cy), (cx, cy + 7), (cx + 5, cy + 5)], 'W')
        c.line(cx, cy, cx, cy + 7, 'K'); c.line(cx, cy, cx + 5, cy + 5, 'K')
    c.rect(3, 3, 6, 5, 'S'); c.rect(4, 2, 4, 1, 'S'); c.px(9, 5, 'B'); c.px(9, 6, 'B')


def ps15_kaleidoscope(c, f):  # a kaleidoscope turns: a mirrored pattern in nothing but blues
    a0 = f * math.pi / 16
    for x in range(31):
        for y in range(32):
            dx, dy = x - 15, y - 15
            r = math.hypot(dx, dy)
            if r > 14:
                continue
            a = (math.atan2(dy, dx) - a0) % (math.pi / 3)
            a = min(a, math.pi / 3 - a)
            v = int(r / 3 + a * 6) % 3
            c.px(x, y, ['b', 'B', 'C'][v])
    c.ring(15, 15, 14.5, 'K')


# ======================= KONG ON KONG 杠上开花 =======================
def kong(c, x, y, s='d', n=4, edge='K'):
    """A kong drawn as four tiles stacked with 2 px peeks."""
    for b in range(3, 0, -1):
        c.rect(x, y - 2 * b, 7, 10, 'K'); c.rect(x + 1, y - 2 * b + 1, 5, 1, 'v')
    t(c, x, y, s, n, edge=edge)


def bloom(c, cx, cy, r, petal='R', centre='Y'):
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        c.disc(round(cx + r * math.cos(a)), round(cy + r * math.sin(a)), r * 0.7, petal)
    c.disc(cx, cy, max(r * 0.5, 0.8), centre)


def kk1_sprout_bloom(c, f):  # a shoot comes up out of a kong and opens into a flower
    kong(c, 12, 20)
    h = min(f * 2, 10)
    c.rect(15, 12 - h + 2, 1, h, 'G')
    if f >= 5:
        c.line(15, 9, 12, 7, 'L')
    if f >= 7:
        bloom(c, 15, 4 if f >= 7 else 6, min((f - 6) * 0.8, 3.2), 'R')
    if f >= 12:
        glint(c, f, (26, 5), (4, 5))


def kk2_plum_branch(c, f):  # a plum branch reaches over the kong, its blossoms opening one by one
    kong(c, 3, 20)
    kong(c, 21, 20)
    c.line(0, 4, 30, 10, 't'); c.line(12, 6, 18, 14, 't')
    for k, (x, y) in enumerate(((5, 5), (13, 6), (23, 8), (17, 12), (28, 10))):
        if f >= 2 + k * 2:
            bloom(c, x, y, 1.6, 'P', 'Y')


def kk3_petals(c, f):  # cherry petals drift down and settle on top of the kong
    kong(c, 12, 20)
    for k in range(6):
        u = clamp01((f - k * 2) / 8)
        x = 4 + k * 4 + 3 * math.sin(u * 2 * math.pi + k)
        y = lerp(-2, 11 + (k % 2), u)
        if u >= 1:
            x = 13 + k
        c.rect(round(x), round(y), 2, 1, 'P'); c.px(round(x), round(y) + 1, 'R')


def kk4_jack_box(c, f):  # a box made of a kong's tiles springs open and a flower pops out
    c.box(8, 18, 15, 12, 'v', edge='K')
    for x in (11, 15, 19):
        c.rect(x, 19, 1, 10, 'w')
    pop = f >= 4
    if pop:
        h = min((f - 4) * 3, 12)
        bob = [0, -1, 0, 1][f % 4] if f >= 8 else 0
        for k in range(0, h, 2):
            c.rect(14 + (k // 2) % 2, 17 - k, 2, 1, 'S')
        bloom(c, 15, 17 - h + bob, 3.5, 'R')
        c.rect(6, 15, 4, 3, 'v') ; c.rect(6, 14, 4, 1, 'K')
    else:
        c.rect(7, 16, 17, 2, 'K')
    c.rect(24, 22, 3, 2, 'S'); c.rect(27, 21 + (f % 2), 1, 4, 'S')


def kk5_sunflower(c, f):  # a sunflower on top of the kong turns its face toward the sun
    kong(c, 12, 20)
    c.rect(15, 8, 1, 6, 'G'); c.line(15, 12, 18, 10, 'L')
    turn = min(f, 8) / 8
    cx = round(15 + 3 * turn)
    for k in range(10):
        a = k * math.pi / 5
        c.px(round(cx + 5 * math.cos(a) * (1 - turn * 0.4)), round(6 + 5 * math.sin(a)), 'Y')
        c.px(round(cx + 4 * math.cos(a) * (1 - turn * 0.4)), round(6 + 4 * math.sin(a)), 'Y')
    c.disc(cx, 6, 2.5, 't')
    c.disc(28, 3, 2, 'y')


def kk6_bouquet(c, f):  # the kong is wrapped like a bouquet, and the flowers open one by one
    tri(c, [(5, 12), (26, 12), (15, 31)], 'v')
    tri(c, [(9, 12), (22, 12), (15, 28)], 'w')
    for i, x in enumerate((9, 13, 17, 21)):
        c.rect(x, 18, 3, 6, 'W'); c.px(x + 1, 19, 'B')
    c.rect(12, 24, 7, 2, 'R')
    for k, (x, y, col) in enumerate(((9, 8, 'R'), (15, 5, 'P'), (21, 8, 'Y'), (12, 12, 'O'), (19, 12, 'R'))):
        if f >= 1 + k * 2:
            bloom(c, x, y, 1.8, col, 'y' if col != 'Y' else 'O')


def kk7_bee(c, f):  # a bee loops around the kong and lands on the flower that blooms on top
    kong(c, 12, 20)
    c.rect(15, 7, 1, 7, 'G')
    bloom(c, 15, 5, 3 if f >= 4 else 1.5, 'R')
    if f < 12:
        a = f * math.pi / 4
        bx, by = 15 + 11 * math.cos(a), 14 + 7 * math.sin(a)
    else:
        bx, by = 15, 1
    bx, by = round(bx), round(by)
    c.rect(bx - 1, by, 3, 2, 'Y'); c.px(bx, by, 'K')
    c.px(bx - 1, by - 1, 'W'); c.px(bx + 1, by - 1, 'W')


def kk8_cactus(c, f):  # a cactus in a kong-tile pot puts out a pink flower
    c.box(8, 21, 15, 10, 'v', edge='K')
    for x in (11, 15, 19):
        c.rect(x, 22, 1, 8, 'w')
    c.rect(12, 7, 7, 14, 'G'); c.rect(12, 7, 1, 14, 'L')
    c.rect(7, 12, 5, 3, 'G'); c.rect(7, 8, 3, 4, 'G')
    c.rect(19, 14, 5, 3, 'G'); c.rect(21, 10, 3, 4, 'G')
    for (x, y) in ((14, 10), (16, 15), (13, 18)):
        c.px(x, y, 'g')
    if f >= 6:
        bloom(c, 15, 5, min((f - 5) * 0.7, 2.8), 'P', 'Y')


def kk9_spin_open(c, f):  # a bud on the kong spins and unfolds its petals
    kong(c, 12, 20)
    r = min(f * 0.5, 5)
    a0 = f * 0.4
    for k in range(6):
        a = a0 + k * math.pi / 3
        c.disc(round(15 + r * math.cos(a)), round(7 + r * math.sin(a)), 1.5 + r * 0.25, 'R' if k % 2 else 'P')
    c.disc(15, 7, 1.5, 'Y')


def kk10_dandelion(c, f):  # a dandelion on the kong turns to a puff, and the seeds blow away
    kong(c, 12, 20)
    c.rect(15, 8, 1, 6, 'G')
    if f < 5:
        c.disc(15, 6, 2.5, 'Y')
    else:
        for k in range(10):
            a = k * math.pi / 5
            gone = f >= 8 + k // 2
            if gone:
                u = f - 8 - k // 2
                x, y = 15 + 4 * math.cos(a) + u * 3, 6 + 4 * math.sin(a) - u
            else:
                x, y = 15 + 4 * math.cos(a), 6 + 4 * math.sin(a)
            c.px(round(x), round(y), 'W')
        c.px(15, 6, 'v')


def kk11_vase(c, f):  # a vase built from kong tiles; flowers are put in it one at a time
    for k in range(4):
        c.rect(9 + k * 3, 18, 3, 12, 'v'); c.rect(9 + k * 3, 18, 1, 12, 'K')
    c.rect(9, 18, 13, 1, 'K'); c.rect(21, 18, 1, 12, 'K'); c.rect(9, 30, 13, 1, 'K')
    for k, (x, col) in enumerate(((10, 'R'), (15, 'Y'), (20, 'P'))):
        if f < 2 + k * 4:
            continue
        drop = max(0, 2 - (f - 2 - k * 4)) * 4
        top = 6 + (k % 2) * 3 - drop
        c.line(15, 18, x, top + 2, 'G')
        bloom(c, x, top, 2, col, 'y' if col != 'Y' else 'O')


def kk12_rose_vine(c, f):  # a climbing rose winds up the kong and blooms at the top
    kong(c, 12, 20)
    n = min(f + 1, 12)
    pts = [(9, 30), (10, 27), (12, 25), (10, 23), (9, 20), (11, 17), (13, 15), (11, 12), (10, 9), (12, 7), (14, 6), (15, 5)]
    for a, b in zip(pts[:n], pts[1:n]):
        c.line(a[0], a[1], b[0], b[1], 'G')
    for k in (3, 6, 9):
        if n > k:
            c.px(pts[k][0] - 1, pts[k][1], 'L')
    if f >= 11:
        bloom(c, 16, 4, 2.6, 'R', 'r')


def kk13_replacement(c, f):  # the replacement tile is drawn from the end of the wall and turns into a flower
    for x in range(1, 30, 4):
        c.rect(x, 2, 4, 5, 'K'); c.rect(x + 1, 3, 2, 3, 'G')
    kong(c, 2, 20)
    u = clamp01((f - 2) / 5)
    x, y = lerp(25, 18, u), lerp(2, 18, u)
    if f < 9:
        t(c, round(x), round(y), up=f >= 6)
    else:
        bloom(c, 21, 22, min((f - 8) * 1.0, 4), 'R')
        c.rect(21, 26, 1, 5, 'G')


def kk14_four_petals(c, f):  # four tiles, a kong, swing out like the four petals of a flower
    a = min(f, 8) / 8 * math.pi / 4
    for k in range(4):
        ang = k * math.pi / 2 + a
        x, y = 15 + 8 * math.cos(ang), 15 + 8 * math.sin(ang)
        t(c, round(x) - 3, round(y) - 5, 'd', 4, edge='P' if f >= 8 else 'K')
    c.disc(15, 15, 3, 'Y')
    if f >= 12:
        glint(c, f, (27, 3))


def kk15_ladybug(c, f):  # a ladybug climbs up the kong to the flower at the top
    kong(c, 12, 20)
    c.rect(15, 7, 1, 7, 'G')
    bloom(c, 15, 4, 2.8, 'P')
    y = 28 - min(f, 11) * 2
    x = 19 if y > 8 else 17
    c.disc(x, y, 1.6, 'R'); c.px(x, y, 'K'); c.px(x, y - 2, 'K')


# ======================= ROBBING THE KONG 抢杠 =======================
def rk1_grab(c, f):  # APPROVED: a fourth tile is laid on a pung, and a hand darts in and grabs it first
    for i, x in enumerate(X3):
        t(c, x, 20, 'c', 7)
    if f < 5:
        t(c, 12, round(lerp(0, 8, f / 4)), 'c', 7)
        hx = 31
    elif f < 7:
        hx = round(lerp(31, 13, (f - 4) / 2))
        t(c, 12, 8, 'c', 7)
    else:
        hx = round(lerp(13, 22, clamp01((f - 7) / 3)))
        t(c, hx - 1, 8, 'c', 7, edge='Y' if f >= 10 and f % 2 == 0 else 'K')
    c.rect(hx + 4, 10, 9, 5, 'T')
    for k in range(3):
        c.rect(hx + 1 + k, 9 + k * 2, 3, 1, 'T')
    if f >= 11:
        glint(c, f, (4, 6))


def rk2_claw(c, f):  # a claw machine drops, grabs the top tile of a kong, and lifts it away
    c.rect(0, 0, 31, 2, 'S')
    for i, x in enumerate(X3):
        t(c, x, 21, 'd', 7)
    down = [0, 3, 6, 9, 9, 6, 3, 0][min(f, 7)] if f < 12 else 0
    c.rect(15, 2, 1, 4 + down, 'S')
    cy = 6 + down
    closed = 4 <= f
    c.line(15, cy, 12 + (2 if closed else 0), cy + 4, 'S'); c.line(15, cy, 18 - (2 if closed else 0), cy + 4, 'S')
    if f >= 4:
        t(c, 12, cy + 2, 'd', 7, edge='Y' if f >= 8 else 'K')
    else:
        t(c, 12, 11, 'd', 7)


def rk3_lasso(c, f):  # a lasso loops out and ropes the fourth tile
    for i, x in enumerate(X3):
        t(c, x, 20, 'c', 3)
    tx = 12 if f < 8 else round(lerp(12, 2, clamp01((f - 8) / 4)))
    t(c, tx, 6, 'c', 3, edge='Y' if f >= 8 else 'K')
    if f < 6:
        r = 3 + f
        c.ring(4 + f * 2, 10, min(r, 5), 'o')
        c.line(0, 15, 4 + f * 2, 12, 'o')
    else:
        c.ring(tx + 3, 11, 5, 'o')
        c.line(0, 15, tx - 1, 12, 'o')


def rk4_raccoon(c, f):  # a masked raccoon sneaks up and runs off with the fourth tile
    for i, x in enumerate(X3):
        t(c, x, 20, 'b', 8)
    x = round(lerp(-10, 12, clamp01(f / 5))) if f < 8 else round(lerp(12, 34, clamp01((f - 8) / 6)))
    if f < 7:
        t(c, 12, 9, 'b', 8)
    c.rect(x, 13, 10, 6, 's')
    c.rect(x + 8, 10, 5, 5, 's'); c.rect(x + 9, 12, 4, 1, 'K'); c.px(x + 10, 12, 'W')
    c.rect(x - 4, 13, 4, 2, 'K'); c.rect(x - 4, 13, 1, 2, 's')
    c.rect(x + 1, 19, 2, 1, 'K'); c.rect(x + 7, 19, 2, 1, 'K')
    if f >= 7:
        t(c, x + 1, 3, 'b', 8)


def rk5_pickpocket(c, f):  # a tile pokes out of a pocket, and two fingers slip it out
    c.rect(2, 4, 27, 27, 'b')
    c.rect(6, 12, 19, 14, 'B')
    c.rect(6, 12, 19, 1, 'C')
    rise = min(max(f - 3, 0) * 3, 18)
    t(c, 12, 8 - rise + 6, 'c', 1, edge='Y' if f >= 10 else 'K')
    c.rect(6, 13, 19, 13, 'B')
    c.rect(6, 12, 19, 1, 'C')
    if f >= 3:
        fy = 10 - rise + 6
        c.rect(19, fy, 8, 2, 'T'); c.rect(19, fy + 3, 7, 2, 'T')


def rk6_cat_paw(c, f):  # a cat on the table bats the top tile off the kong
    for i, x in enumerate(X3):
        t(c, x, 21, 'd', 2)
    swipe = f >= 6
    if f < 6:
        t(c, 12, 10, 'd', 2)
    else:
        u = clamp01((f - 6) / 4)
        t(c, round(lerp(12, 24, u)), round(lerp(10, 6, u) + 12 * u * u), 'd', 2)
    c.disc(4, 8, 4, 'O'); s2.tri(c, [(1, 5), (2, 1), (4, 4)], 'O'); s2.tri(c, [(5, 4), (7, 1), (8, 5)], 'O')
    c.px(3, 8, 'K'); c.px(6, 8, 'K')
    px = 9 if not swipe else 15
    c.rect(6, 11, px - 4, 3, 'O'); c.disc(px, 12, 2, 'O')


def rk7_crook(c, f):  # a shepherd's crook reaches in from the side and yanks the fourth tile away
    for i, x in enumerate(X3):
        t(c, x, 20, 'b', 3)
    if f < 6:
        hx = round(lerp(31, 19, clamp01(f / 4)))
        t(c, 12, 8, 'b', 3)
    else:
        hx = round(lerp(19, 31, clamp01((f - 6) / 5)))
        t(c, hx - 7, 8, 'b', 3, edge='Y')
    c.rect(hx, 6, 12, 2, 'o')
    c.ring(hx, 10, 3, 'o')
    for (x, y) in list(c.p):
        if c.p[(x, y)] == 'o' and x > hx and 8 <= y <= 13:
            del c.p[(x, y)]


def rk8_vacuum(c, f):  # a vacuum nozzle hoovers the fourth tile right off the top
    for i, x in enumerate(X3):
        t(c, x, 20, 'd', 8)
    c.rect(20, 0, 3, 8, 'S'); c.rect(14, 6, 9, 4, 'S'); c.rect(14, 10, 4, 1, 'K')
    if f < 9:
        u = clamp01((f - 3) / 5)
        t(c, 12, round(lerp(9, 2, u)) + 0, 'd', 8)
        for k in range(3):
            if f % 2:
                c.px(13 + k * 2, 12 + k, 'w')
    else:
        glint(c, f, (8, 6))
    c.rect(14, 6, 9, 4, 'S'); c.rect(14, 10, 4, 1, 'K')


def rk9_diverter(c, f):  # a tile rides a conveyor toward the kong; a swinging arm knocks it onto your side
    c.rect(0, 14, 31, 2, 'S')
    for x in range(0, 31, 3):
        c.px((x + f) % 31, 15, 's')
    for i, x in enumerate((17, 24)):
        t(c, x, 20, 'c', 6)
    arm = f >= 5
    c.rect(11, 2, 2, 4, 'R')
    c.line(12, 5, 12 + (4 if arm else 0), 13, 'R')
    if f < 5:
        t(c, f * 2, 4, 'c', 6)
    else:
        u = clamp01((f - 5) / 4)
        t(c, round(lerp(10, 2, u)), round(lerp(4, 20, u)), 'c', 6, edge='Y' if f >= 9 else 'K')


def rk10_tug(c, f):  # a tug of war over a tile; your side wins and pulls it across
    pull = [0, -1, 1, -2, 1, 2, 4, 6, 8, 8, 8, 8, 8, 8, 8, 8][f]
    c.rect(0, 15, 31, 1, 'o')
    t(c, 12 - pull, 10, 'c', 9, edge='Y' if f >= 8 else 'K')
    c.rect(0, 14, 3, 3, 'T'); c.rect(28, 14, 3, 3, 'T')
    c.rect(15, 26, 1, 5, 'W')
    c.rect(1, 29, 29, 1, 'S')


def rk11_intercept(c, f):  # a tile is tossed toward the kong, and a leaping figure intercepts it mid-air
    for i, x in enumerate((20, 24)):
        t(c, x, 20, 'b', 9)
    if f < 6:
        x, y = arc((0, 18), (22, 10), f / 10, 10)
        t(c, round(x), round(y), 'b', 9)
    jy = [0, 0, 0, 2, 6, 9, 10, 9, 6, 3, 0, 0, 0, 0, 0, 0][f]
    bx, by = 11, 24 - jy
    c.disc(bx, by - 8, 2, 'T')
    c.rect(bx - 1, by - 6, 3, 6, 'R')
    c.line(bx, by, bx - 2, by + 4, 'b'); c.line(bx, by, bx + 2, by + 4, 'b')
    c.line(bx + 1, by - 6, bx + 3, by - 10, 'T')
    if f >= 6:
        t(c, bx + 1, by - 17, 'b', 9, edge='Y')


def rk12_jenga(c, f):  # a tower of tiles; one is pushed out of the middle and the tower still stands
    for j in range(6):
        y = 27 - j * 4
        if j % 2 == 0:
            for k in range(3):
                if not (j == 2 and k == 1 and f >= 4):
                    c.rect(9 + k * 5, y, 5, 4, 'K'); c.rect(10 + k * 5, y + 1, 3, 2, 'v')
        else:
            c.rect(9, y, 15, 4, 'K'); c.rect(10, y + 1, 13, 2, 'w')
    if f >= 4:
        u = clamp01((f - 4) / 4)
        x = round(lerp(14, 25, u))
        c.rect(x, 19, 5, 4, 'Y' if f >= 8 else 'K'); c.rect(x + 1, 20, 3, 2, 'v')
        if f < 8:
            c.rect(6, 20, 3, 2, 'T')
    if f >= 10:
        glint(c, f, (27, 8))


def rk13_laser(c, f):  # a heist: a tile is lowered on a wire through the laser beams and lifted out
    for k in range(4):
        on = not (f >= 4 and f < 12 and k in (1, 2))
        c.line(0, 6 + k * 5, 30, 11 + k * 5 - 3, 'R' if on else 'D')
    c.box(8, 24, 15, 7, 'S', edge='s')
    down = [0, 2, 5, 9, 13, 17, 17, 13, 9, 5, 2, 0, 0, 0, 0, 0][f]
    c.rect(15, 0, 1, 2 + down, 'W')
    if 6 <= f:
        t(c, 12, 2 + down, 'd', 9, edge='Y' if f >= 11 else 'K')
    else:
        t(c, 12, 17, 'd', 9)
        c.rect(13, 1 + down, 5, 2, 'S')


def rk14_chopsticks(c, f):  # chopsticks pinch the fourth tile off the kong and lift it away
    for i, x in enumerate(X3):
        t(c, x, 20, 'c', 4)
    lift = [0, 0, 0, 0, 0, 2, 4, 6, 8, 8, 8, 8, 8, 8, 8, 8][f]
    down = [8, 6, 3, 0, 0][min(f, 4)]
    ty = 9 - lift
    t(c, 12, ty, 'c', 4, edge='Y' if f >= 9 else 'K')
    grip = 0 if f >= 4 else 2
    c.line(10 - grip, ty - 6 - down, 21, -2 - down, 'o')
    c.line(20 + grip, ty - 6 - down + 6, 28, -2 - down, 'o') if False else c.line(19 + grip, ty + 2 - down, 29, -3 - down, 'o')


def rk15_spider(c, f):  # a spider drops on its thread, grabs the fourth tile, and climbs back up with it
    for i, x in enumerate(X3):
        t(c, x, 20, 'b', 6)
    d = [0, 3, 6, 8, 8, 6, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0][f]
    sy = 2 + d
    c.rect(15, 0, 1, sy, 'W')
    if f >= 4:
        t(c, 12, sy + 3, 'b', 6, edge='Y' if f >= 8 else 'K')
    else:
        t(c, 12, 11, 'b', 6)
    c.disc(15, sy + 1, 2, 'K')
    for k in (-1, 1):
        c.line(15, sy + 1, 15 + k * 4, sy - 1, 'K'); c.line(15, sy + 2, 15 + k * 4, sy + 4, 'K')
    c.px(14, sy, 'R'); c.px(16, sy, 'R')


# ======================= LAST TILE CATCH 海底捞月 =======================
def moon(c, x, y, r=3, col='y'):
    c.disc(x, y, r, col)


def lt1_net(c, f):  # a net dips into the sea and scoops up the moon's reflection, which turns into the last tile
    moon(c, 25, 4, 2.5, 'v')
    water(c, 16, f)
    if f < 8:
        moon(c, 15, 22, 2.5, 'y')
    u = clamp01((f - 3) / 5)
    nx, ny = 15, round(lerp(10, 22, math.sin(u * math.pi)) if f < 8 else 6)
    c.line(nx + 4, ny - 2, 30, ny - 12, 'o')
    c.ring(nx, ny, 4, 'W')
    if f >= 8:
        t(c, nx - 3, ny - 3, 'd', 1, edge='Y')


def lt2_diver(c, f):  # a diver swims down to the sea floor and comes back up holding the last tile
    water(c, 3, 0, 'b', 'B')
    c.rect(0, 29, 31, 3, 'o')
    t(c, 21, 19, 'd', 1, edge='Y' if f % 2 else 'K') if f < 7 else None
    y = [5, 9, 13, 17, 19, 19, 19, 16, 12, 8, 5, 4, 4, 4, 4, 4][f]
    x = [8, 10, 13, 16, 18, 18, 18, 16, 14, 12, 10, 9, 9, 9, 9, 9][f]
    c.rect(x, y, 6, 3, 'K'); c.rect(x + 6, y, 2, 2, 'T'); c.rect(x + 6, y, 2, 1, 'C')
    c.rect(x - 3, y + 1, 3, 1, 'Y')
    if f >= 7:
        t(c, x + 1, y + 3, 'd', 1, edge='Y')
    for k in range(2):
        c.px(x + 8, y - 2 - k * 2 - (f % 2), 'C')


def lt3_sub_light(c, f):  # a little submarine's headlight sweeps the sea floor and finds the last tile
    c.rect(0, 0, 31, 32, 'n')
    c.rect(0, 28, 31, 4, 'D')
    a = -0.2 + min(f, 9) * 0.07
    sx, sy = 6, 8
    for r in range(4, 26):
        for w in range(-r // 4, r // 4 + 1):
            x = sx + r * math.cos(a) - w * math.sin(a)
            y = sy + r * math.sin(a) + w * math.cos(a)
            c.px(round(x), round(y), 'b')
    t(c, 20, 19, 'd', 1, edge='Y' if f >= 9 and f % 2 else 'K')
    c.rect(0, 6, 7, 5, 'Y'); c.rect(2, 4, 3, 2, 'Y'); c.px(4, 8, 'C')


def lt4_last_in_wall(c, f):  # the wall gets shorter tile by tile; the very last tile glows and wins
    left = max(8 - f, 1)
    for k in range(left):
        x = 2 + k * 3
        c.rect(x, 12, 3, 8, 'K'); c.rect(x + 1, 13, 1, 6, 'G')
    if left == 1:
        t(c, 2, 11, 'd', 1, up=f >= 9, edge='Y' if f >= 9 else 'K')
        moon(c, 22, 8, 4, 'y')
        c.disc(24, 7, 3.5, None) if False else None
    for k in range(min(f, 8)):
        c.rect(14 + (k % 4) * 4, 24 + (k // 4) * 3, 3, 2, 'w')


def lt5_hourglass(c, f):  # an hourglass runs down to its very last grain, and that grain is the moon
    c.rect(7, 2, 17, 2, 'o'); c.rect(7, 28, 17, 2, 'o')
    for y in range(4, 28):
        w = 1 + abs(y - 16) * 7 // 12
        c.px(15 - w, y, 'S'); c.px(15 + w, y, 'S')
    top = max(10 - f, 0)
    for y in range(16 - top, 16):
        w = abs(y - 16) * 7 // 12
        c.rect(15 - w + 1, y, max(2 * w - 1, 1), 1, 'y')
    pile = min(f, 10)
    for y in range(27 - pile, 27):
        w = abs(y - 16) * 7 // 12
        c.rect(15 - w + 1, y, max(2 * w - 1, 1), 1, 'Y')
    if f >= 11:
        c.disc(15, 16, 1.5, 'W')
        glint(c, f, (27, 4))


def lt6_whale(c, f):  # a whale surfaces and its spout lifts the moon tile into the air
    water(c, 20, f)
    c.disc(13, 21, 8, 'b'); c.rect(4, 20, 20, 5, 'b'); c.px(17, 18, 'W')
    c.rect(3, 17, 3, 3, 'b')
    sp = min(max(f - 3, 0) * 2, 10)
    for k in range(sp):
        c.px(12 + (k % 2), 12 - k, 'C')
    if f >= 5:
        t(c, 9, 2 - 0 + (10 - sp) - 2 if sp < 10 else 0, 'd', 1, edge='Y' if f >= 10 else 'K')


def lt7_crab(c, f):  # a crab scuttles along the sea floor carrying the moon tile
    water(c, 3, 0, 'b', 'B')
    c.rect(0, 28, 31, 4, 'o')
    x = round(lerp(-8, 12, clamp01(f / 9)))
    c.rect(x, 24, 9, 4, 'R'); c.px(x + 3, 23, 'K'); c.px(x + 5, 23, 'K')
    for k in range(3):
        c.px(x + k * 3 + (f % 2), 28, 'R')
    c.rect(x - 1, 20, 2, 4, 'R'); c.rect(x + 8, 20, 2, 4, 'R')
    t(c, x + 1, 10, 'd', 1, edge='Y' if f >= 10 and f % 2 else 'K')


def lt8_anchor(c, f):  # an anchor is let down; when it comes up, the moon tile is hooked on it
    water(c, 9, f)
    d = [0, 4, 8, 12, 15, 15, 12, 8, 4, 0, 0, 0, 0, 0, 0, 0][f]
    c.rect(15, 0, 1, 6 + d, 'S')
    ay = 6 + d
    c.rect(14, ay, 3, 7, 'S'); c.line(10, ay + 4, 15, ay + 8, 'S'); c.line(20, ay + 4, 15, ay + 8, 'S')
    if f >= 5:
        t(c, 17, ay + 4, 'd', 1, edge='Y' if f >= 9 else 'K')
    else:
        t(c, 17, 23, 'd', 1)
    c.rect(0, 30, 31, 2, 'o')


def lt9_reach(c, f):  # a hand reaches down into the dark sea toward the moon's reflection and lifts out the tile
    c.rect(0, 0, 31, 12, 'n')
    moon(c, 24, 5, 3, 'v')
    water(c, 12, f, 'b', 'C')
    if f < 7:
        c.disc(15, 22, 3, 'y')
    d = [0, 3, 6, 9, 10, 10, 10, 7, 4, 1, 0, 0, 0, 0, 0, 0][f]
    c.rect(13, 0, 5, 4 + d, 'T')
    if f >= 6:
        t(c, 12, 4 + d, 'd', 1, edge='Y')


def lt10_octopus(c, f):  # an octopus on the sea floor holds up the moon tile in one arm
    water(c, 2, 0, 'b', 'B')
    c.disc(15, 15, 6, 'P'); c.px(13, 15, 'W'); c.px(17, 15, 'W')
    for k in range(6):
        x = 6 + k * 4
        wave = round(2 * math.sin(f * 0.8 + k))
        c.line(15, 19, x + wave, 28, 'P')
    up = min(f, 6)
    c.line(20, 16, 26, 14 - up, 'P')
    t(c, 23, 3 - up // 3 + 4, 'd', 1, edge='Y' if f >= 8 and f % 2 else 'K')


def lt11_jellyfish(c, f):  # a jellyfish rises, glowing like a moon, carrying the last tile in its tentacles
    c.rect(0, 0, 31, 32, 'n')
    y = 18 - min(f, 10)
    c.disc(15, y, 6, 'C'); c.rect(9, y, 13, 1, 'b')
    for k in range(5):
        c.line(11 + k * 2, y + 1, 11 + k * 2 + round(math.sin(f + k)), y + 6, 'C')
    t(c, 12, y + 4, 'd', 1, edge='Y' if f >= 10 else 'K')
    for (x, yy) in ((3, 25), (27, 20), (6, 8)):
        c.px(x, (yy - f) % 32, 'C')


def lt12_monkeys(c, f):  # monkeys hang in a chain from a branch to fish the moon out of a well
    c.line(0, 1, 30, 3, 't')
    c.rect(4, 22, 23, 10, 'S'); c.rect(7, 22, 17, 10, 'n')
    moon(c, 15, 27, 2.5, 'y') if f < 10 else None
    n = min(f // 3 + 1, 4)
    for k in range(n):
        x, y = 15, 3 + k * 5
        c.disc(x, y + 1, 2, 'o'); c.px(x - 1, y + 1, 'K'); c.px(x + 1, y + 1, 'K')
        c.rect(x, y + 3, 1, 2, 'o')
    if f >= 10:
        t(c, 12, 3 + n * 5, 'd', 1, edge='Y')


def lt13_seabed(c, f):  # fish swim past the moon tile resting on the sand, glowing at the bottom of the sea
    water(c, 1, 0, 'b', 'B')
    c.rect(0, 27, 31, 5, 'o')
    t(c, 12, 17, 'd', 1, edge='Y' if f % 4 < 2 else 'K')
    for k in range(3):
        x = (f * 2 + k * 11) % 40 - 5
        y = 5 + k * 6
        c.rect(x, y, 5, 3, ['O', 'Y', 'R'][k]); tri(c, [(x - 3, y - 1), (x, y + 1), (x - 3, y + 3)], ['O', 'Y', 'R'][k])
    c.line(4, 27, 5, 20, 'G'); c.line(26, 27, 27, 21, 'G')


def lt14_lighthouse(c, f):  # a lighthouse beam sweeps the night sea and lights on the last tile in the water
    c.rect(0, 0, 31, 22, 'n')
    water(c, 22, f)
    c.rect(2, 8, 5, 14, 'W'); c.rect(2, 12, 5, 2, 'R'); c.rect(2, 17, 5, 2, 'R'); c.rect(1, 5, 7, 3, 'S')
    a = -0.6 + min(f, 9) * 0.15
    for r in range(4, 30):
        for w in range(-r // 5, r // 5 + 1):
            x = 4 + r * math.cos(a) - w * math.sin(a)
            y = 6 + r * math.sin(a) + w * math.cos(a)
            if (round(x), round(y)) not in c.p or c.p[(round(x), round(y))] in ('n', 'b', 'B'):
                c.px(round(x), round(y), 'y' if y < 22 else 'C')
    t(c, 20, 18, 'd', 1, edge='Y' if f >= 9 and f % 2 else 'K')


def lt15_moon_phase(c, f):  # the moon wanes to a last thin sliver, then comes back full as the winning tile
    c.rect(0, 0, 31, 32, 'n')
    if f < 8:
        c.disc(15, 15, 9, 'y')
        off = 18 - f * 2
        c.disc(15 + off - 17 + 4, 15, 9, 'n') if f > 0 else None
    else:
        t(c, 12, 10, 'd', 1, edge='Y' if f % 2 else 'K')
        c.ring(15, 15, 11, 'y')
    for (x, y) in ((3, 4), (27, 27), (26, 5), (4, 26)):
        if (x + f) % 3:
            c.px(x, y, 'W')


# ======================= LAST DISCARD CATCH 河底捞鱼 =======================
def fish_tile(c, x, y, edge='K'):
    t(c, x, y, 'b', 1, edge=edge)


def ld1_bear(c, f):  # a bear stands in the river and catches a fish-tile as it leaps
    water(c, 20, f)
    c.disc(9, 18, 7, 't'); c.disc(9, 9, 4, 't'); c.px(7, 8, 'K'); c.px(11, 8, 'K'); c.disc(6, 5, 1.5, 't'); c.disc(12, 5, 1.5, 't')
    if f < 7:
        x, y = arc((28, 22), (13, 10), f / 7, 8)
        fish_tile(c, round(x), round(y))
    else:
        fish_tile(c, 12, 9, 'Y')
    c.rect(14, 12, 4, 3, 't')


def ld2_heron(c, f):  # a heron stands still in the shallows, then strikes and comes up with a tile
    water(c, 22, f)
    c.rect(9, 6, 7, 9, 'W'); c.rect(8, 15, 1, 12, 'o'); c.rect(12, 15, 1, 12, 'o')
    strike = 5 <= f <= 7
    nx, ny = (20, 20) if strike else (18, 4)
    c.line(15, 6, nx - 2, ny + 1, 'W')
    c.rect(nx - 3, ny - 1, 4, 3, 'W'); c.px(nx - 2, ny, 'K'); c.line(nx, ny + 1, nx + 4, ny + 1, 'Y')
    if f >= 8:
        fish_tile(c, 22, 1, 'Y')


def ld3_fish_trap(c, f):  # a woven fish trap is pulled up from the riverbed with the last tile inside
    water(c, 8, f)
    y = [20, 20, 20, 18, 15, 11, 7, 4, 2, 2, 2, 2, 2, 2, 2, 2][f]
    c.rect(15, 0, 1, y, 'o')
    for k in range(5):
        c.rect(8, y + k * 4, 15, 1, 'T')
    for k in range(6):
        c.rect(8 + k * 3, y, 1, 18, 'T')
    fish_tile(c, 12, y + 4, 'Y' if f >= 8 else 'K')
    for k in range(6):
        c.rect(9 + k * 3, y + 6, 1, 6, 'T')


def ld4_salmon(c, f):  # fish leap up a small waterfall; the last one is caught in mid-air
    c.rect(0, 16, 14, 16, 's'); water(c, 22, f)
    for k in range(3):
        u = (f - k * 4) / 4
        if 0 <= u <= 1:
            x, y = arc((24, 24), (8, 12), u, 8)
            c.rect(round(x), round(y), 5, 3, 'O'); c.px(round(x), round(y) + 1, 'K')
    if f >= 12:
        fish_tile(c, 8, 2, 'Y')
        glint(c, f, (26, 4))


def ld5_hands(c, f):  # two hands grab for a slippery fish-tile wriggling in the river, and hold it
    water(c, 18, f)
    wig = [-2, 2, -1, 1][f % 4] if f < 10 else 0
    fish_tile(c, 12 + wig, 12 + (f % 2 if f < 10 else 0), 'Y' if f >= 10 else 'K')
    close = min(f, 10) / 10
    c.rect(round(lerp(0, 6, close)), 14, 6, 5, 'T'); c.rect(round(lerp(25, 19, close)), 14, 6, 5, 'T')


def ld6_stones(c, f):  # river stones are turned over one by one; under the last one is the tile
    water(c, 8, f)
    for k in range(4):
        x = 2 + k * 7
        if f >= 3 + k * 3 and k == 3:
            fish_tile(c, x, 14, 'Y' if f % 2 else 'K')
        elif f >= 3 + k * 3:
            c.disc(x + 3, 26, 3, 's')
        else:
            c.disc(x + 3, 20, 3.5, 'S'); c.px(x + 2, 18, 'W')


def ld7_seal(c, f):  # a seal pops out of the river and balances the last tile on its nose
    water(c, 22, f)
    c.disc(13, 22, 7, 's'); c.disc(15, 13, 4, 's'); c.px(16, 12, 'K'); c.rect(18, 13, 2, 1, 'K')
    bal = [-1, 0, 1, 0][f % 4] if f >= 6 else 0
    if f < 6:
        x, y = arc((28, 22), (16, 2), f / 6, 6)
        fish_tile(c, round(x), round(y))
    else:
        fish_tile(c, 16 + bal, 1, 'Y' if f >= 10 else 'K')


def ld8_spear(c, f):  # a fisher's spear jabs into the river and comes up with the tile on its tip
    water(c, 12, f)
    d = [0, 0, 4, 9, 11, 11, 8, 5, 2, 0, 0, 0, 0, 0, 0, 0][f]
    c.line(28, 0 + d - 2, 16, 12 + d, 'o')
    c.rect(15, 12 + d, 2, 2, 'S')
    if f >= 4:
        fish_tile(c, 12, 14 + d - 9, 'Y' if f >= 8 else 'K')
    else:
        fish_tile(c, 12, 20)


def ld9_ladle(c, f):  # discarded tiles float down the river; a ladle scoops out the very last one
    water(c, 14, f)
    for k in range(3):
        x = (f * 2 + k * 10) % 34 - 4
        if k < 2:
            c.rect(x, 15, 5, 3, 'W')
    u = clamp01((f - 6) / 4)
    lx, ly = 18, round(lerp(18, 6, u))
    c.line(lx + 5, ly - 1, 30, ly - 10, 'S')
    c.disc(lx, ly + 2, 4, 'S'); c.rect(lx - 4, ly - 2, 9, 4, None) if False else None
    fish_tile(c, lx - 3, ly - 6 + 3, 'Y' if f >= 10 else 'K')


def ld10_waterwheel(c, f):  # a waterwheel turns in the river and lifts the last tile up in one of its buckets
    water(c, 20, f)
    a0 = f * math.pi / 16
    for k in range(8):
        a = a0 + k * math.pi / 4
        c.line(15, 15, round(15 + 12 * math.cos(a)), round(15 + 12 * math.sin(a)), 'o')
    c.ring(15, 15, 12, 't')
    a = a0 + math.pi / 2
    bx, by = round(15 + 12 * math.cos(a)), round(15 + 12 * math.sin(a))
    fish_tile(c, bx - 3, by - 5, 'Y' if by < 10 else 'K')
    c.disc(15, 15, 2, 't')


def ld11_beaver_dam(c, f):  # tiles drift down the river and stack against a beaver's dam; the last one fits on top
    water(c, 16, f)
    for k in range(4):
        c.rect(20, 18 + k * 3, 10, 3, 't' if k % 2 else 'o')
    c.disc(25, 12, 3, 'o'); c.px(27, 11, 'K'); c.rect(28, 13, 2, 2, 'W')
    n = min(f // 3 + 1, 4)
    for k in range(n):
        x = 12 if k < 3 else 12
        fish_tile(c, x - (k % 2), 20 - k * 3 if k < 3 else 9, 'Y' if k == 3 else 'K')


def ld12_otter(c, f):  # an otter floats on its back, holding the last tile on its tummy
    water(c, 20, f)
    bob = [0, 0, 1, 1][f % 4]
    c.rect(4, 17 + bob, 22, 5, 'o'); c.disc(26, 18 + bob, 3, 'o'); c.px(27, 17 + bob, 'K'); c.rect(1, 19 + bob, 3, 2, 'o')
    t(c, 11, 8 + bob, 'b', 1, edge='Y' if f >= 8 and f % 2 else 'K')
    c.rect(10, 16 + bob, 2, 2, 'o'); c.rect(18, 16 + bob, 2, 2, 'o')


def ld13_crocodile(c, f):  # a crocodile's jaws snap shut on the last discard as it floats past
    water(c, 18, f)
    open_ = [4, 6, 8, 8, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0][f]
    c.rect(2, 18, 20, 4, 'G'); c.rect(2, 18 - open_ - 3, 20, 3, 'G')
    c.px(18, 18 - open_ - 4, 'Y'); c.px(18, 18 - open_ - 5, 'K')
    for x in range(4, 22, 3):
        c.px(x, 17, 'W'); c.px(x + 1, 18 - open_, 'W')
    if f < 5:
        fish_tile(c, 30 - f * 4, 10, 'K')
    else:
        fish_tile(c, 22, 9, 'Y' if f >= 7 else 'K')


def ld14_duck(c, f):  # a duck dives head-first into the river and pops up with a tile in its beak
    water(c, 18, f)
    dive = 4 <= f < 9
    if not dive:
        c.disc(13, 18, 5, 'W'); c.disc(17, 12, 3, 'L'); c.rect(20, 12, 3, 2, 'O'); c.px(17, 11, 'K')
        c.rect(7, 16, 3, 2, 'W')
        if f >= 9:
            fish_tile(c, 21, 3, 'Y')
    else:
        c.rect(11, 14, 4, 4, 'W'); c.rect(12, 12, 2, 2, 'O')
        c.px(9, 15, 'C'); c.px(17, 14, 'C')


def ld15_fishbowl(c, f):  # the last fish-tile swims into a round fish bowl and the bowl glows
    c.disc(15, 17, 12, 'C')
    c.rect(4, 6, 23, 3, None) if False else None
    for x in range(31):
        for y in range(0, 8):
            c.p.pop((x, y), None)
    c.ring(15, 17, 12, 'W')
    c.rect(7, 29, 17, 2, 'S')
    x = round(lerp(-8, 12, clamp01(f / 8)))
    fish_tile(c, x, 12, 'Y' if f >= 9 and f % 2 else 'K')
    for k in range(3):
        c.px(20 + k, 10 - ((f + k * 2) % 4), 'W')


STD = [st1_blocks, st2_popsicle, st3_tops, st4_egg, st5_baby_puff, st6_cupcakes, st7_sushi, st8_nesting, st9_notes,
       st10_ice_cream, st11_seesaw, st12_crane, st13_gumballs, st14_scales, st15_sign]
PS = [ps1_swatches, ps2_clear_pond, ps3_roller, ps4_sorter, ps5_sieve, ps6_tile_fan, ps7_waterfall, ps8_chameleon,
      ps9_dominoes, ps10_ink_drop, ps11_jigsaw, ps12_crayon, ps13_ice_drink, ps14_fill_bucket, ps15_kaleidoscope]
KK = [kk1_sprout_bloom, kk2_plum_branch, kk3_petals, kk4_jack_box, kk5_sunflower, kk6_bouquet, kk7_bee, kk8_cactus,
      kk9_spin_open, kk10_dandelion, kk11_vase, kk12_rose_vine, kk13_replacement, kk14_four_petals, kk15_ladybug]
RK = [rk1_grab, rk2_claw, rk3_lasso, rk4_raccoon, rk5_pickpocket, rk6_cat_paw, rk7_crook, rk8_vacuum, rk9_diverter,
      rk10_tug, rk11_intercept, rk12_jenga, rk13_laser, rk14_chopsticks, rk15_spider]
LT = [lt1_net, lt2_diver, lt3_sub_light, lt4_last_in_wall, lt5_hourglass, lt6_whale, lt7_crab, lt8_anchor, lt9_reach,
      lt10_octopus, lt11_jellyfish, lt12_monkeys, lt13_seabed, lt14_lighthouse, lt15_moon_phase]
LD = [ld1_bear, ld2_heron, ld3_fish_trap, ld4_salmon, ld5_hands, ld6_stones, ld7_seal, ld8_spear, ld9_ladle,
      ld10_waterwheel, ld11_beaver_dam, ld12_otter, ld13_crocodile, ld14_duck, ld15_fishbowl]
SHEETS = {'smallthreedragons': STD, 'puresuit': PS, 'kongonkong': KK, 'robbingthekong': RK, 'lasttile': LT,
          'lastdiscard': LD}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fns in SHEETS.items():
        s2.sheet(fns, 16, f'{out}/{name}.png')
    del random, htile, C
