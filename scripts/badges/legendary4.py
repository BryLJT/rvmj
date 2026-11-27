"""Legendary badges, group 3: Heavenly Hand, Earthly Hand, Four Concealed Pungs. 15 separate ideas each, 16 frames.

Run:  python3 -I tools/legendary4.py <out_dir>
Most designs centre on column 15 of a 31-px grid (column 31 empty), like the approved badges.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from legendary import SI, face, face_w, tile  # noqa: E402

TIAN = ['.#######.', '....#....', '....#....', '#########', '....#....', '...#.#...', '..#...#..', '.#.....#.',
        '#.......#']
DI = ['.#..#....', '.#..#.##.', '.#.####.#', '####.#..#', '.#..#.#.#', '.#..#.###', '.##.#....', '##..#...#',
      '....#####']
HAND = ['E', 'Z', 'F', 'B']


def glyph(c, rows, x, y, col, k=1):
    for j, row in enumerate(rows):
        for i, b in enumerate(row):
            if b == '#':
                c.rect(x + i * k, y + j * k, k, k, col)


def letter(c, code, cx, y, col=None, k=1):
    face(c, code, cx - face_w(code, k) // 2, y, k, col)


def back(c, x, y, w=7, h=10, edge='K'):
    """A face-down tile: green back with a light top edge."""
    c.rect(x, y, w, h, edge)
    c.rect(x + 1, y + 1, w - 2, h - 2, 'G')
    c.rect(x + 1, y + 1, w - 2, 1, 'L')


def four_x():
    return [2, 9, 16, 23]


def cloud(c, cx, cy, r, col='W', edge='S'):
    for dx, dy, k in ((-r, 1, 0.7), (0, -1, 1.0), (r, 1, 0.7)):
        c.disc(cx + dx, cy + dy, r * k + 0.5, edge)
    for dx, dy, k in ((-r, 1, 0.7), (0, -1, 1.0), (r, 1, 0.7)):
        c.disc(cx + dx, cy + dy, r * k - 0.5, col)


# ======================= HEAVENLY HAND 天糊 =======================
TIAN_COL = 'y'
BEAMS = {  # (stripe A, stripe B) for the light beam in hh1_beam
    'original': ('v', 'y'),
    'gold': ('y', 'Y'),
    'white': ('W', 'v'),
    'sky blue': ('C', 'W'),
    'pink': ('P', 'v'),
    'rainbow': None,
}


def hh1_beam(c, f, beam='rainbow', tian=True):  # clouds part and a rainbow beam with 天 on it falls on the hand; the tiles turn face up in it
    part = min(f, 5)
    if f >= 5:
        for y in range(8, 19):
            half = 2 + (y - 8) * 11 // 10
            if BEAMS[beam] is None:
                for x in range(15 - half, 15 + half + 1):
                    band = ['R', 'O', 'Y', 'L', 'C', 'P'][min((x - (15 - half)) * 6 // (2 * half + 1), 5)]
                    c.px(x, y, band)
            else:
                a, b = BEAMS[beam]
                c.rect(15 - half, y, half * 2 + 1, 1, a if y % 2 else b)
    if tian and f >= 6:
        pts = {(11 + i, 10 + j) for j, row in enumerate(TIAN) for i, ch in enumerate(row) if ch == '#'}
        for (x, y) in pts:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) not in pts and y + dy < 19:
                    c.px(x + dx, y + dy, 'n')
        for (x, y) in pts:
            c.px(x, y, TIAN_COL if f >= 7 else 'o')
    cloud(c, 7 - part, 7, 3.5)
    cloud(c, 23 + part, 7, 3.5)
    for i, x in enumerate(four_x()):
        if f >= 7 + i:
            tile(c, x, 19, 7, 10, HAND[i], edge='Y' if f >= 12 and f % 2 == 0 else 'K')
        else:
            back(c, x, 19)


def hh2_tile_rain(c, f):  # tiles drop out of the sky and land already as a winning hand
    cloud(c, 15, 3, 5)
    for i, x in enumerate(four_x()):
        t = f - 2 * i
        if t < 0:
            continue
        y = 19 if t >= 3 else [7, 11, 16][t]
        if t < 3:
            c.rect(x + 3, y - 4, 1, 3, 'C')
        tile(c, x, y, 7, 10, HAND[i], edge='Y' if f >= 12 and f % 2 == 0 else 'K')
    c.rect(1, 29, 29, 1, 'g')


def hh3_shooting_star(c, f):  # a shooting star streaks down and strikes the dealer's East tile
    t = min(f, 7) / 7
    if f < 8:
        x, y = round(2 + 14 * t), round(1 + 10 * t)
        for k in range(1, 6):
            c.px(x - k, y - k * 10 // 14, 'y' if k < 3 else 'O')
        c.sparkle(x, y, 2, 'W')
    lit = f >= 8
    c.box(9, 13, 13, 17, 'W', edge='Y' if lit and f % 2 == 0 else 'K')
    c.rect(10, 27, 11, 1, 'G')
    letter(c, 'E', 15, 16, 'R' if lit else None, 2)
    if lit:
        r = min(f - 7, 4)
        for k in range(8):
            a = k * math.pi / 4
            c.px(round(15 + (r + 9) * math.cos(a)), round(21 + (r + 9) * math.sin(a) * 0.8), 'y')


def hh4_stopwatch(c, f):  # a stopwatch starts, and the hand is already won at 0:00; the dial flashes
    c.rect(13, 0, 5, 2, 'S')
    c.rect(14, 2, 3, 2, 'S')
    press = 1 if f in (1, 2) else 0
    c.rect(14, 0 + press, 3, 1, 'R')
    c.disc(15, 18, 12, 'K')
    win = f >= 3
    c.disc(15, 18, 11, 'y' if win and f % 2 == 0 else 'W')
    for k in range(12):
        a = k * math.pi / 6
        c.px(round(15 + 9 * math.cos(a)), round(18 + 9 * math.sin(a)), 'S')
    c.rect(15, 9, 1, 9, 'R')
    s2.text(c, '0', 14, 20, 'K')
    if win:
        glyph(c, TIAN, 11, 11, 'r') if False else None
        c.sparkle(27, 6, [1, 2][f % 2])
        c.sparkle(3, 6, [2, 1][f % 2])


def hh5_rainbow(c, f):  # a rainbow arcs out band by band over 天
    bands = ['R', 'O', 'Y', 'L', 'B', 'P']
    for b, col in enumerate(bands):
        if f < b:
            continue
        r = 15 - b
        sweep = min((f - b + 1) / 4, 1) * math.pi
        for k in range(120):
            a = math.pi - sweep * k / 119
            c.px(round(15 + r * math.cos(a)), round(25 - r * math.sin(a)), col)
    glyph(c, TIAN, 11, 16, 'Y' if f >= 9 else 's')
    cloud(c, 3, 26, 2)
    cloud(c, 27, 26, 2)


def hh6_halo(c, f):  # a golden halo comes down from above and settles over a 天 tile
    c.box(9, 11, 13, 19, 'W')
    c.rect(10, 27, 11, 2, 'G')
    glyph(c, TIAN, 11, 15, 'R')
    y = min(f, 8)
    hy = -2 + y
    for x in range(8, 23):
        dy = round(2 * math.sqrt(max(0, 1 - ((x - 15) / 7.5) ** 2)))
        c.px(x, hy + 3 - dy, 'Y')
        c.px(x, hy + 3 + dy, 'Y')
    if f >= 9:
        for k in range(3):
            c.px(8 + k * 7, hy + 7 + (f + k) % 2, 'y')
        c.sparkle(26, 12, [1, 2][f % 2])


def die(c, x, y, n):
    c.box(x, y, 9, 9, 'W')
    spots = {1: [(4, 4)], 2: [(2, 2), (6, 6)], 3: [(2, 2), (4, 4), (6, 6)], 4: [(2, 2), (6, 2), (2, 6), (6, 6)],
             5: [(2, 2), (6, 2), (4, 4), (2, 6), (6, 6)], 6: [(2, 2), (6, 2), (2, 4), (6, 4), (2, 6), (6, 6)]}
    for sx, sy in spots[n]:
        c.px(x + sx, y + sy, 'R' if n in (1, 4) else 'K')


def hh7_dice(c, f):  # the dealer rolls the dice to start, and before anyone plays the whole hand flips up a winner
    hop = [0, 4, 6, 4, 1, 0, 0][min(f, 6)]
    hop2 = [2, 0, 4, 6, 3, 0, 0][min(f, 6)]
    die(c, 5, 6 - hop, [3, 5, 2, 6, 4, 6, 6][min(f, 6)])
    die(c, 17, 6 - hop2, [4, 1, 6, 2, 5, 6, 6][min(f, 6)])
    for i, x in enumerate(four_x()):
        if f >= 8:
            tile(c, x, 19, 7, 10, HAND[i], edge='Y' if f % 2 == 0 else 'K')
        else:
            back(c, x, 19)


def hh8_lucky_cat(c, f):  # a lucky cat waves its paw and holds up a 天 coin
    c.disc(15, 22, 9, 'W')
    c.rect(6, 22, 19, 9, 'W')
    c.disc(15, 10, 7, 'W')
    for sx in (-1, 1):
        s2.tri(c, [(15 + sx * 7, 2), (15 + sx * 3, 5), (15 + sx * 7, 7)], 'W')
        c.px(15 + sx * 6, 4, 'R')
    c.rect(11, 9, 2, 2, 'K')
    c.rect(18, 9, 2, 2, 'K')
    c.px(15, 12, 'R')
    c.rect(9, 16, 13, 2, 'R')
    c.disc(15, 18, 1.5, 'Y')
    up = [0, 2, 4, 2][f % 4]
    c.rect(22, 9 - up, 4, 8, 'W')
    c.rect(22, 9 - up, 4, 1, 'v')
    c.disc(11, 25, 4, 'Y')
    c.ring(11, 25, 4, 'o')
    glyph(c, ['#####', '..#..', '#####', '.#.#.', '#...#'], 9, 23, 'o')
    c.rect(6, 30, 19, 1, 'w')


def hh9_parachute(c, f):  # a parcel drifts down from the sky on a parachute and opens to a winning tile
    y = min(f, 9) * 2 - 2
    landed = f >= 10
    if not landed:
        for x in range(3, 28):
            h = round(6 * math.sqrt(max(0, 1 - ((x - 15) / 12.5) ** 2)))
            c.rect(x, y + 6 - h, 1, h, 'R' if (x // 4) % 2 else 'W')
        c.line(4, y + 6, 13, y + 15, 's')
        c.line(26, y + 6, 17, y + 15, 's')
        c.box(12, y + 15, 7, 6, 'o')
        c.rect(15, y + 15, 1, 6, 'Y')
    else:
        tile(c, 12, 19, 7, 10, 'Z', edge='Y' if f % 2 == 0 else 'K')
        for x in range(3, 28, 2):
            c.px(x, 29, 'R')
        c.sparkle(15, 14, [1, 2][f % 2])
    c.rect(1, 30, 29, 1, 'g')


def hh10_palm(c, f):  # an open hand waits; a glowing tile floats down out of the sky into it
    c.rect(6, 23, 19, 6, 'T')
    for k in range(4):
        c.rect(6 + k * 5, 18 + (k % 2), 4, 6, 'T')
    c.rect(2, 20, 4, 6, 'T')
    c.rect(6, 29, 19, 2, 't')
    y = min(f, 8) * 2 - 6
    tile(c, 12, y, 7, 10, 'B', edge='Y' if f >= 8 else 'K')
    if f < 9:
        c.px(15, y - 2, 'y')
        c.px(15, y - 4, 'y')
    else:
        c.sparkle(5, 8, [1, 2][f % 2])
        c.sparkle(25, 8, [2, 1][f % 2])


def hh11_big_tian(c, f):  # a big tile marked 天, with sparkles that twinkle at its corners
    c.box(7, 2, 17, 27, 'W')
    c.rect(8, 26, 15, 2, 'G')
    glyph(c, TIAN, 11, 9, 'R')
    glyph(c, ['###', '..#', '###', '#..', '###'] if False else ['.'], 0, 0, 'K')
    a = [2, 1, 0, 0, 0, 1, 2, 1][f % 8]
    b = [0, 0, 1, 2, 2, 1, 0, 0][f % 8]
    c.sparkle(4, 4, a)
    c.sparkle(27, 27, b)
    c.sparkle(27, 4, [0, 1, 0, 0, 1, 0, 0, 1][f % 8])
    if f >= 8:
        c.rect(8, 3, 15, 1, 'y' if f % 2 == 0 else 'W')


def hh12_sky_lantern(c, f):  # a sky lantern marked 天 lights and rises into the night
    y = 14 - min(max(f - 3, 0), 10)
    for j in range(13):
        w = 11 + j // 3
        c.rect(15 - w // 2, y + j, w, 1, 'O' if f >= 2 else 'w')
    c.rect(11, y + 13, 9, 1, 'o')
    glyph(c, TIAN, 11, y + 2, 'r' if f >= 2 else 's')
    if f >= 2:
        fl = [2, 3, 2, 1][f % 4]
        c.rect(15, y + 14, 1, fl, 'y')
    for (sx, sy) in ((3, 4), (27, 9), (5, 20), (26, 24), (20, 2)):
        if (sx + f) % 3:
            c.px(sx, sy, 'W')


def hh13_cloud_to_tian(c, f):  # a cloud drifts in and reshapes itself into the character 天
    t = min(max(f - 3, 0) / 7, 1)
    rnd = random.Random(5)
    cloud_px = set()
    tmp = {}
    cx = 15 + max(0, 3 - f) * 3
    for dx, dy, r in ((-7, 2, 6), (0, -1, 8), (7, 2, 6)):
        for x in range(32):
            for y in range(32):
                if (x - cx - dx) ** 2 + (y - 15 - dy) ** 2 <= r * r:
                    cloud_px.add((x, y))
    glyph_px = {(6 + i * 2 + a, 6 + j * 2 + b) for j, r in enumerate(TIAN) for i, ch in enumerate(r) if ch == '#'
                for a in (0, 1) for b in (0, 1)}
    for p in cloud_px | glyph_px:
        r = rnd.random()
        if p in glyph_px and r < t:
            tmp[p] = 'Y' if f >= 11 else 'W'
        elif p in cloud_px and r >= t:
            tmp[p] = 'W' if p not in glyph_px else 'v'
    for (x, y), col in tmp.items():
        c.px(x, y, col)
    if f >= 12:
        c.sparkle(28, 3, [1, 2][f % 2])


def hh14_snow_globe(c, f):  # a snow globe is shaken; the snow settles and 天 shows inside
    c.disc(15, 13, 12, 'C')
    c.ring(15, 13, 12, 'W')
    c.rect(5, 25, 21, 5, 'o')
    c.rect(7, 25, 17, 1, 'Y')
    settle = min(f / 10, 1)
    glyph(c, TIAN, 11, 9, 'R' if settle > 0.6 else 'b')
    rnd = random.Random(f // 2 if f < 10 else 99)
    for k in range(int(26 * (1 - settle)) + 2):
        a, r = rnd.random() * 2 * math.pi, rnd.random() * 10
        c.px(round(15 + r * math.cos(a)), round(13 + r * math.sin(a)), 'W')
    for x in range(6, 25):
        if settle > 0.3:
            c.px(x, 23, 'W')
        if settle > 0.7:
            c.px(x, 22, 'W' if x % 3 else 'v')
    if f >= 12:
        c.sparkle(27, 3, [1, 2][f % 2])


def hh15_crystal_ball(c, f):  # a crystal ball swirls, then shows 天 glowing inside
    c.disc(15, 13, 12, 'P')
    c.disc(15, 13, 11, 'b')
    for k in range(14):
        a = f * 0.6 + k * 0.45
        r = 10 - k * 0.6
        c.px(round(15 + r * math.cos(a)), round(13 + r * math.sin(a)), 'C' if f < 9 else 'P')
    if f >= 8:
        glyph(c, TIAN, 11, 9, 'y' if f >= 10 else 'P')
    c.px(9, 7, 'W')
    c.px(10, 6, 'W')
    c.rect(8, 25, 15, 2, 'o')
    c.rect(6, 27, 19, 3, 't')
    if f >= 12:
        c.sparkle(28, 4, [1, 2][f % 2])


# ======================= EARTHLY HAND 地糊 =======================
def ea1_claim(c, f):  # the dealer's very first discard slides across the table, and a hand snaps it up at once
    c.rect(0, 0, 31, 32, 'g')
    c.rect(1, 1, 29, 30, 'G')
    for i, x in enumerate(four_x()):
        back(c, x, 1, 7, 5)
    t = min(f, 5)
    y = 7 + t * 2
    lifted = f >= 9
    ty = y - (min(f - 9, 3) * 2 if lifted else 0)
    tile(c, 12, ty, 7, 10, 'F', edge='Y' if f >= 7 else 'K')
    if f >= 6:
        reach = min(f - 6, 2)
        hy = 30 - reach * 4
        c.rect(10, hy, 11, 6, 'T')
        for k in range(4):
            c.rect(10 + k * 3, hy - 3, 2, 4, 'T')
    if f in (7, 8):
        c.sparkle(25, 14, 2, 'y')
        c.sparkle(5, 16, 2, 'y')


def ea2_globe(c, f):  # the earth turns on its stand, then 地 lights on it
    land = ['......................................', '...####..............###......',
            '..######.......##...#####.....', '..#######.....####..######....', '...#####......####...####.....',
            '....###........###....###.....', '.....##.........##.....##..##.', '......#.........#.......#.###.',
            '.......#.......##..........##.', '......................#.......', '..............................']
    for x in range(4, 27):
        for y in range(2, 25):
            if (x - 15) ** 2 + (y - 13) ** 2 <= 11 ** 2:
                row = land[(y - 2) * len(land) // 23]
                ch = row[(x + f * 2) % 30]
                c.px(x, y, 'G' if ch == '#' else 'B')
    c.ring(15, 13, 11.5, 'b')
    c.line(26, 6, 26, 22, 'o') if False else None
    c.rect(14, 25, 3, 3, 'o')
    c.rect(9, 28, 13, 2, 'o')
    if f >= 11:
        glyph(c, DI, 11, 9, 'Y' if f % 2 == 0 else 'y')


def ea3_volcano(c, f):  # a volcano rumbles and erupts a tile, which lands in front of it
    shake = (f % 2) if f < 5 else 0
    for j in range(16):
        w = 7 + j * 3 // 2 * 1
        c.rect(15 - w // 2 + shake, 15 + j, w, 1, 't' if j % 3 else 'o')
    c.rect(12 + shake, 15, 7, 1, 'O' if f >= 3 else 't')
    if 5 <= f < 11:
        t = (f - 5) / 5
        x = 15 + 8 * t
        y = 14 - 12 * 4 * t * (1 - t) + 6 * t
        tile(c, round(x) - 3, round(y) - 5, 7, 10, 'F')
        c.px(13, 12, 'O')
        c.px(17, 10, 'R')
    if f >= 11:
        tile(c, 21, 19, 7, 10, 'F', edge='Y' if f % 2 else 'K')
    if f >= 5:
        for k in range(min(f - 4, 4)):
            c.px(14 - k, 16 + k * 2, 'O')
            c.px(17 + k, 16 + k * 2, 'O')
    c.rect(0, 30, 31, 1, 'g')


def ea4_quake(c, f):  # the ground shakes and cracks open; a tile rises out of the crack
    sh = [0, 1, -1, 1, 0, 0][min(f, 5)]
    c.rect(0, 20 + 0, 31, 12, 't')
    c.rect(0, 20, 31, 2, 'G')
    crack = [(5, 20), (9, 23), (12, 21), (15, 25), (19, 22), (22, 24), (26, 20)]
    shown = min(f, 6)
    for a, b in zip(crack[:shown], crack[1:shown + 1]):
        c.line(a[0] + sh, a[1], b[0] + sh, b[1], 'K')
    if f >= 6:
        rise = min((f - 6) * 3, 12)
        tile(c, 12, 24 - rise, 7, 10, 'B', edge='Y' if f >= 11 and f % 2 else 'K')
        c.rect(10, 24, 11, 1, 'K')
        c.rect(8, 25, 15, 7, 't')
    if f < 5:
        for k in range(3):
            c.px(4 + k * 11 + sh, 18 - (f % 2), 'o')


def ea5_mole(c, f):  # whack-a-mole: moles pop up, and the middle one comes up holding the winning tile
    for x in (5, 15, 25):
        c.rect(x - 4, 26, 9, 3, 'n')
        c.rect(x - 5, 28, 11, 3, 't')
    pops = {5: (1, 4), 25: (4, 7), 15: (8, 16)}
    for x, (a, b) in pops.items():
        if a <= f < b:
            up = min(f - a + 1, 3) if x != 15 else min(f - a + 1, 4)
            y = 27 - up * 3
            c.rect(x - 3, y, 7, 27 - y, 'o')
            c.rect(x - 2, y - 1, 5, 1, 'o')
            c.px(x - 2, y + 2, 'K')
            c.px(x + 2, y + 2, 'K')
            c.rect(x - 1, y + 3, 3, 2, 'T')
            c.px(x, y + 3, 'P')
            if x == 15 and up >= 3:
                tile(c, 12, y - 11, 7, 10, 'Z', edge='Y' if f >= 12 and f % 2 == 0 else 'K')


def ea6_shovel(c, f):  # APPROVED (with a bigger tile): a shovel digs into a mound; dirt flies and a 發 tile turns up
    c.rect(0, 24, 31, 8, 't')
    for x in range(1, 30):
        h = round(4 * math.sqrt(max(0, 1 - ((x - 15) / 14.5) ** 2)))
        c.rect(x, 24 - h, 1, h, 'o')
    dig = f // 3
    depth = [0, 3, 1, 4][f % 4] if f < 12 else 0
    if f < 12:
        sx, sy = 23, 3 + depth
        c.line(sx + 6, sy - 6, sx + 1, sy + 4, 'T')
        c.rect(sx - 2, sy + 4, 5, 5, 'S')
        if f % 4 == 3:
            for k in range(3):
                c.px(18 + k * 3, 10 - k, 'o')
    rise = min(dig * 4, 15)
    if f >= 3:
        tile(c, 4, 24 - rise, 12, 17, 'F', edge='Y' if f >= 12 and f % 2 == 0 else 'K', k=2)
        c.rect(2, 24, 16, 8, 't')
        c.rect(2, 24, 16, 1, 'o')
    if f >= 12:
        c.sparkle(22, 6, [1, 2][f % 2])


def ea7_fishing(c, f):  # a fishing line hooks the dealer's first discard out of the water
    c.line(0, 1, 18, 3, 'o')
    for x in range(31):
        c.rect(x, 20 + (1 if (x + f) % 6 < 3 else 0), 1, 12, 'b')
        c.px(x, 20 + (1 if (x + f) % 6 < 3 else 0), 'B')
    pull = [0, 0, 0, 1, 2, 4, 8, 12, 15, 15, 15, 15, 15, 15, 15, 15][f]
    ty = 22 - pull
    c.line(18, 3, 15, ty - 1, 'W')
    tile(c, 12, ty, 7, 10, 'E', edge='Y' if f >= 9 and f % 2 else 'K')
    c.rect(20 + 0, 21 - pull, 0, 0, 'K')
    if f in (1, 2):
        c.px(15, 19, 'W')
    if 5 <= f <= 7:
        c.sparkle(10, 20, 2, 'C')
        c.sparkle(21, 20, 2, 'C')


def ea8_mitt(c, f):  # the first discard is thrown, and it smacks into a catcher's mitt
    if f < 7:
        t = f / 6
        x = 1 + 17 * t
        y = 18 - 14 * 4 * t * (1 - t)
        tile(c, round(x), round(y) - 5, 7, 10, 'S')
    closed = f >= 7
    c.disc(24, 17, 7, 'o')
    c.disc(24, 17, 5, 't' if not closed else 'o')
    for k in range(3):
        c.rect(26 + k, 9 + k, 3, 2, 'T')
    if closed:
        tile(c, 19, 12, 7, 10, 'S', edge='Y' if f % 2 else 'K')
        c.rect(26, 11, 5, 12, 'o')
        if f in (7, 8):
            c.sparkle(18, 8, 3, 'y')


def ea9_hoop(c, f):  # the first discard is tossed into a hoop: swish
    c.rect(26, 1, 3, 30, 'S')
    c.box(20, 2, 10, 9, 'W', edge='R')
    c.rect(18, 11, 11, 1, 'O')
    net = [0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 0][f]
    for k in range(5):
        c.line(18 + k * 2, 12, 20 + k + net, 18, 'W')
    if f < 9:
        t = min(f / 7, 1)
        x = 2 + 19 * t
        y = 24 - 34 * t * (1 - t) - 12 * t
        if f >= 8:
            y = 14
        tile(c, round(x) - 3, round(y) - 5, 7, 10, 'N')
    else:
        tile(c, 19, 21, 7, 10, 'N', edge='Y' if f % 2 else 'K')
        c.sparkle(9, 6, [1, 2][f % 2])


def ea10_pickaxe(c, f):  # a pickaxe strikes a rock; cracks spread and the rock splits to show 地
    split = 0 if f < 9 else min((f - 8) * 2, 6)
    rock = 'S'
    for x in range(3, 28):
        for y in range(8, 30):
            if ((x - 15) / 12.5) ** 2 + ((y - 19) / 11) ** 2 <= 1:
                off = -split if x <= 15 else split
                c.px(x + off, y, rock if (x + y) % 7 else 's')
    if split:
        glyph(c, DI, 11, 14, 'Y')
    cracks = [(15, 9), (14, 13), (16, 17), (14, 22), (15, 28)]
    n = min(f // 2, 4)
    if not split:
        for a, b in zip(cracks[:n], cracks[1:n + 1]):
            c.line(a[0], a[1], b[0], b[1], 'K')
    if f < 9:
        sw = f % 2
        hx, hy = (22, 2) if sw == 0 else (19, 5)
        c.line(hx, hy, hx + 7, hy + 6, 'T')
        c.line(hx - 4, hy + 3, hx + 3, hy - 3, 'S')
        if sw:
            c.sparkle(16, 8, 1, 'y')


def ea11_strata(c, f):  # digging down through layers of earth to a tile buried at the bottom
    layers = ['G', 'o', 't', 'T', 's', 'S', 'D']
    off = min(f, 10) * 2
    for y in range(32):
        d = y + off
        c.rect(0, y, 31, 1, layers[min(d // 7, 6)])
        if (d * 7) % 11 == 0:
            c.px((d * 5) % 31, y, 'w')
    ty = 34 - off
    if ty < 32:
        tile(c, 12, min(ty, 18), 7, 10, 'W', edge='Y' if f >= 11 and f % 2 else 'K')
    c.rect(15, 0, 1, max(0, min(ty, 18)), 'K') if f < 10 else None


def ea12_mushroom(c, f):  # a mushroom pushes up out of the ground; its cap is marked 地
    c.rect(0, 28, 31, 3, 't')
    c.rect(0, 28, 31, 1, 'G')
    h = min(f * 2, 10)
    c.rect(12, 28 - h, 7, h, 'v')
    cap = min(max(f - 3, 0), 4) / 4
    if cap:
        rows = round(12 * cap)
        top = 18 - rows
        for j in range(rows):
            w = min(25, 11 + j * 3) if j < 5 else 25
            w = round(w * (0.6 + 0.4 * cap))
            w -= (w + 1) % 2
            c.rect(15 - w // 2, top + j, w, 1, 'R')
        c.rect(15 - 12, 17, 25, 1, 'r') if cap >= 1 else None
    if f >= 8:
        glyph(c, DI, 11, 7, 'W')
        for (x, y) in ((6, 14), (24, 14)):
            c.disc(x, y, 1, 'W')
    if f >= 12:
        c.sparkle(28, 3, [1, 2][f % 2])


def ea13_magnet(c, f):  # a magnet pulls the dealer's first discard across and it snaps on
    c.rect(22, 6, 8, 4, 'R')
    c.rect(22, 22, 8, 4, 'R')
    c.rect(26, 6, 4, 20, 'R')
    c.rect(22, 6, 2, 4, 'S')
    c.rect(22, 22, 2, 4, 'S')
    t = min(f / 8, 1) ** 2
    x = round(1 + 13 * t)
    tile(c, x, 11, 7, 10, 'W', edge='Y' if f >= 9 and f % 2 else 'K')
    if f < 9:
        for k in range(3):
            ax = 20 - ((f + k * 2) % 6)
            c.px(ax, 13 + k * 3, 'C')
            c.px(ax - 1, 13 + k * 3, 'C')
    else:
        c.sparkle(18, 8, 2 if f < 11 else 1, 'y')


def ea14_pottery(c, f):  # clay on a potter's wheel takes the shape of a tile, then gets its 地 glaze
    c.rect(4, 26, 23, 2, 'S')
    c.rect(13, 28, 5, 3, 's')
    for k in range(4):
        x = 5 + ((k * 6 + f * 3) % 21)
        c.px(x, 27, 'W')
    t = min(f / 8, 1)
    w = round(13 - 3 * t)
    h = round(8 + 9 * t)
    x = 15 - w // 2
    y = 26 - h
    if f < 9:
        c.rect(x, y, w, h, 'T')
        c.rect(x, y, 1, h, 'o')
    else:
        c.box(x, y, w, h, 'W')
        c.rect(x + 1, y + h - 2, w - 2, 1, 'G')
        glyph(c, DI, 11, y + 3, 'R' if f >= 10 else 'w')
        if f >= 12:
            c.sparkle(26, 6, [1, 2][f % 2])


def ea15_map(c, f):  # a treasure map: a dotted path draws itself to the X, and the winning tile is there
    c.rect(1, 3, 29, 26, 'v')
    c.rect(1, 3, 29, 1, 'w')
    c.rect(1, 28, 29, 1, 'w')
    path = [(4, 25), (7, 22), (6, 18), (10, 15), (14, 17), (17, 13), (16, 9), (20, 7), (23, 9)]
    n = min(f + 1, len(path))
    k = 0
    for a, b in zip(path[:n], path[1:n]):
        steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
        for t in range(steps):
            if k % 3 != 2:
                c.px(round(a[0] + (b[0] - a[0]) * t / steps), round(a[1] + (b[1] - a[1]) * t / steps), 'r')
            k += 1
    c.line(5, 7, 8, 7, 'G') if False else None
    for (x, y) in ((6, 8), (24, 23)):
        c.rect(x, y, 2, 2, 'G')
        c.px(x, y - 1, 'L')
    if f >= 9:
        tile(c, 20, 10, 7, 10, 'Z', edge='Y' if f % 2 == 0 else 'K')
    else:
        c.line(21, 7, 25, 11, 'R')
        c.line(25, 7, 21, 11, 'R')


# ======================= FOUR CONCEALED PUNGS 四暗刻 =======================
SETS = ['Z', 'F', 'B', 'E']


def cp1_peek(c, f):  # four face-down tiles; each one lifts a corner for a secret peek, then hides again
    for i, x in enumerate(four_x()):
        peek = f // 3 == i and f < 12
        back(c, x, 11)
        if peek or f >= 13:
            lift = 4 if (f % 3 == 1 or f >= 13) else 2
            c.rect(x, 11 - lift, 7, lift + 6, 'K')
            c.rect(x + 1, 12 - lift, 5, lift + 4, 'W')
            letter(c, SETS[i], x + 3, 12 - lift, None)
        for k in range(2):
            c.rect(x, 22 + k * 2, 7, 1, 'g')
    if f >= 13:
        glyph(c, SI, 11, 25, 'y') if False else None


def padlock(c, x, y, closed, col='Y'):
    c.rect(x + 1, y, 5, 1, col)
    c.rect(x + 1, y, 1, 3 if closed else 2, col)
    c.rect(x + 5, y, 1, 3, col)
    c.rect(x, y + 3, 7, 5, col)
    c.px(x + 3, y + 5, 'K')


def cp2_padlocks(c, f):  # four hidden pungs; a padlock drops onto each one and clicks shut
    for i, x in enumerate(four_x()):
        for k in range(2, -1, -1):
            back(c, x, 18 - k * 2)
        t = f - 3 * i
        if t >= 0:
            y = [2, 6, 9][min(t, 2)]
            padlock(c, x, y, closed=t >= 2, col='Y' if t >= 2 else 'y')
    if f >= 12:
        c.sparkle(15, 30, [1, 2][f % 2])


def cp3_ninja(c, f):  # a ninja peeks over a wall of face-down tiles, eyes glinting, then ducks back down
    rise = [0, 2, 5, 7, 7, 7, 7, 7, 7, 5, 2, 0, 0, 3, 7, 7][f]
    hy = 18 - rise
    c.disc(15, hy + 4, 6, 'S')
    c.disc(15, hy + 4, 5, 'N')
    c.rect(9, hy + 2, 13, 3, 'T')
    c.rect(11, hy + 3, 2, 1, 'K')
    c.rect(18, hy + 3, 2, 1, 'K')
    c.rect(9, hy, 13, 1, 'R')
    c.rect(21, hy + 1, 3, 1, 'R')
    if rise >= 7 and f % 3 == 0:
        c.px(12, hy + 3, 'W')
        c.px(19, hy + 3, 'W')
    for i, x in enumerate(four_x()):
        back(c, x, 18, 7, 12)


def cp4_wax_letter(c, f):  # a sealed letter gets four red wax seals, one for each hidden pung
    c.rect(1, 6, 29, 20, 'v')
    c.line(1, 6, 15, 16, 'w')
    c.line(29, 6, 15, 16, 'w')
    c.rect(1, 25, 29, 1, 'w')
    spots = [(6, 10), (24, 10), (6, 21), (24, 21)]
    for i, (x, y) in enumerate(spots):
        t = f - 3 * i
        if t >= 0:
            c.disc(x, y, 3 if t >= 1 else 2, 'R')
            c.disc(x, y, 1.5, 'r')
            letter(c, SETS[i], x, y - 2, 'y') if t >= 2 else None
    if f >= 12:
        glyph(c, SI, 11, 12, 'r')


def cp5_eyes(c, f):  # APPROVED (四 made brighter): in the dark, four pairs of eyes open one by one; then 四 glows gold in the middle
    c.rect(0, 0, 31, 32, 'n')
    spots = [(8, 8), (22, 8), (8, 22), (22, 22)]
    look = [-1, 0, 1, 0][(f // 2) % 4]
    for i, (x, y) in enumerate(spots):
        if f < 2 + 2 * i:
            continue
        blink = (f + i) % 7 == 0
        for dx in (-3, 3):
            if blink:
                c.rect(x + dx - 1, y, 3, 1, 'y')
            else:
                c.rect(x + dx - 1, y - 1, 3, 3, 'y')
                c.px(x + dx + look, y, 'K')
    if f >= 10:
        glyph(c, SI, 11, 12, ['o', 'O', 'Y', 'Y', 'y', 'Y'][min(f - 10, 5)])


def cp6_top_hat(c, f):  # a magician taps the hat and four hidden pungs pop out of it, face down
    c.rect(9, 18, 13, 11, 'N')
    c.rect(9, 18, 1, 11, 's')
    c.rect(9, 25, 13, 2, 'R')
    c.rect(6, 17, 19, 2, 'N')
    c.rect(6, 17, 19, 1, 's')
    tap = f % 4 == 0 and f < 12
    c.line(24, 6 if tap else 4, 19 if tap else 22, 15 if tap else 12, 'K')
    c.px(24, 6 if tap else 4, 'W')
    spots = [(1, 2), (9, 0), (16, 0), (24, 2)]
    for i, (x, y) in enumerate(spots):
        t = f - 2 - 3 * i
        if t < 0:
            continue
        k = min(t, 2)
        px = round(12 + (x - 12) * k / 2)
        py = round(10 + (y - 10) * k / 2)
        back(c, px, py, 7, 9, edge='Y' if f >= 13 and f % 2 else 'K')


def cp7_self_draw(c, f):  # self-drawn: four times a tile comes off the wall and joins the hidden hand face down
    for x in range(1, 30, 4):
        back(c, x, 1, 4, 6)
    draws = min(f // 3, 4)
    for i in range(4):
        x = four_x()[i]
        if i < draws:
            for k in range(2, -1, -1):
                back(c, x, 18 - k * 2, edge='Y' if f >= 13 and f % 2 else 'K')
    if f < 12:
        t = (f % 3) / 2
        tx = round(13 + (four_x()[draws] - 13) * t)
        ty = round(7 + 11 * t)
        back(c, tx, ty)
        c.rect(tx - 1, ty + 9, 9, 3, 'T')


def cp8_shades(c, f):  # a cool face in sunglasses; the lenses reflect the four hidden pungs going by
    c.disc(15, 16, 13, 'T')
    c.rect(4, 11, 23, 2, 'K')
    for x0 in (5, 17):
        c.rect(x0, 11, 9, 7, 'K')
        code = SETS[(f // 4 + (x0 > 10)) % 4]
        if f % 4 != 3:
            c.rect(x0 + 2, 12, 5, 5, 'N')
            letter(c, code, x0 + 4, 12, 'C')
        else:
            c.line(x0 + 1, 17, x0 + 7, 11, 'W')
    c.rect(11, 23, 9, 1, 'o')
    c.rect(18, 22, 2, 1, 'o')


def cp9_periscope(c, f):  # a periscope rises out of the water, turns, and spies a hidden pung
    for x in range(31):
        y = 22 + (1 if (x + f) % 6 < 3 else 0)
        c.rect(x, y, 1, 10, 'b')
        c.px(x, y, 'B')
    up = min(f * 2, 12)
    c.rect(14, 22 - up, 3, up, 'S')
    turn = f >= 7
    if up:
        hx = 14 if not turn else 12
        c.rect(hx, 22 - up - 2, 5, 3, 'S')
        c.rect(hx if turn else hx + 4, 22 - up - 1, 1, 1, 'C')
    if f >= 9:
        for k in range(3):
            back(c, 1 + k * 2, 6 - k * 2 + 6, 7, 10)
        c.line(11, 11, 8, 11, 'y') if f % 2 else None


def cp10_keyhole(c, f):  # through a keyhole you see the hidden pungs, one at a time
    c.rect(0, 0, 31, 32, 'o')
    for y in range(0, 32, 6):
        c.rect(0, y, 31, 1, 't')
    hole = set()
    for x in range(32):
        for y in range(32):
            if (x - 15) ** 2 + (y - 10) ** 2 <= 49 or (abs(x - 15) <= 3 + (y - 10) // 4 and 10 <= y <= 27):
                hole.add((x, y))
    tmp = {}
    for (x, y) in hole:
        tmp[(x, y)] = 'n'
    code = SETS[(f // 4) % 4]
    slide = [3, 0, 0, -3][f % 4]
    t = __import__('sprites').C()
    tile(t, 10 + slide, 5, 11, 15, code, k=2)
    for (x, y), col in t.p.items():
        if (x, y) in hole:
            tmp[(x, y)] = col
    for (x, y), col in tmp.items():
        c.px(x, y, col)
    c.ring(15, 10, 7.5, 'D')


def cp11_eggs(c, f):  # four eggs in a nest crack open one by one; each hatches a tile
    c.rect(1, 25, 29, 5, 'o')
    for x in range(1, 30, 2):
        c.px(x, 25, 't')
        c.px(x + 1, 29, 't')
    for i, x in enumerate((5, 12, 19, 26)):
        t = f - 3 * i
        if t < 2:
            for dy in range(-6, 7):
                for dx in range(-4, 5):
                    if abs(dx) <= 2 and (dx / 2.6) ** 2 + ((dy + (1 if dy < 0 else 0)) / 5.2) ** 2 <= 1:
                        c.px(x + dx, 20 + dy, 'W' if dx < 2 else 'w')
            if t >= 0:
                c.line(x - 2, 19, x - 1, 18, 'K')
                c.line(x - 1, 18, x + 1, 20, 'K')
                c.line(x + 1, 20, x + 2, 19, 'K')
        else:
            tile(c, x - 3, 11, 7, 10, SETS[i], edge='Y' if f >= 13 and f % 2 else 'K')
            c.rect(x - 2, 21, 5, 4, 'W')
            c.px(x - 1, 21, 'K')
            c.px(x + 1, 21, 'K')


def cp12_shadow_play(c, f):  # a shadow-puppet screen: dark shapes of tiles slide in behind it and stack into pungs
    c.rect(0, 2, 31, 26, 'y')
    c.rect(0, 2, 31, 1, 'O' if f < 13 or f % 2 == 0 else 'Y')
    c.rect(0, 27, 31, 1, 'O')
    c.rect(3, 28, 2, 4, 't')
    c.rect(26, 28, 2, 4, 't')
    for i, x in enumerate((3, 10, 17, 24)):
        t = f - 3 * i
        if t < 0:
            continue
        n = 3 if t >= 2 else t + 1
        for k in range(n):
            y = 20 - k * 7 + (0 if t >= 2 else 2)
            c.rect(x, y, 5, 6, 'D')


def cp13_invisible_ink(c, f):  # invisible ink: a candle passes along the blank paper and the hidden pungs appear
    c.rect(1, 4, 29, 18, 'v')
    cx = 3 + min(f, 12) * 2
    for i, x in enumerate(four_x()):
        reveal = cx >= x + 3
        if reveal:
            c.rect(x, 8, 7, 10, 't')
            c.rect(x + 1, 9, 5, 8, 'v')
            letter(c, SETS[i], x + 3, 10, 'o')
    if f < 13:
        c.rect(cx - 1, 25, 3, 6, 'W')
        fl = [2, 3, 2, 3][f % 4]
        c.rect(cx, 25 - fl, 1, fl, 'O')
        c.px(cx, 24, 'y')
        for k in range(2):
            c.px(cx + (f + k) % 2, 21 - k * 2, 'w')
    else:
        c.sparkle(27, 2, [1, 2][f % 2])


def cp14_xray(c, f):  # a bag goes through an X-ray scanner, and the screen shows four pungs hidden inside
    c.rect(0, 27, 31, 2, 'S')
    for x in range(0, 31, 4):
        c.px(x + f % 4, 28, 's')
    bx = -10 + f * 2 if f < 12 else 14
    c.box(bx, 15, 20, 12, 'o')
    c.rect(bx + 7, 13, 6, 2, 't')
    c.box(9, 2, 13, 25, 'N', edge='S')
    for xx in range(10, 21):
        for yy in range(3, 26):
            if (xx, yy) in c.p and 15 <= yy <= 26 and bx <= xx < bx + 20:
                c.px(xx, yy, 'b')
    if bx + 2 <= 20 and bx + 18 >= 10:
        for k in range(4):
            tx = bx + 2 + k * 4
            if 10 <= tx <= 18:
                for kk in range(3):
                    c.rect(tx, 18 + kk * 2, 3, 2, 'C')
    if f >= 12:
        c.rect(9, 2, 13, 1, 'Y' if f % 2 else 'S')


def cp15_fortune_cookies(c, f):  # four fortune cookies crack open one by one; inside each is a hidden pung's tile
    for i, x in enumerate(four_x()):
        t = f - 3 * i
        cx = x + 3
        if t < 1:
            for j, w in enumerate([3, 5, 5, 5, 3]):
                c.rect(cx - w // 2, 19 + j, w, 1, 'Y')
            c.rect(cx, 19, 1, 5, 'O')
        else:
            c.rect(cx - 3, 22, 2, 4, 'Y')
            c.rect(cx + 2, 22, 2, 4, 'Y')
            tile(c, x, 10, 7, 10, SETS[i], edge='Y' if f >= 13 and f % 2 else 'K')
    c.rect(0, 27, 31, 2, 'r')


HEAVEN = [hh1_beam, hh2_tile_rain, hh3_shooting_star, hh4_stopwatch, hh5_rainbow, hh6_halo, hh7_dice, hh8_lucky_cat,
          hh9_parachute, hh10_palm, hh11_big_tian, hh12_sky_lantern, hh13_cloud_to_tian, hh14_snow_globe,
          hh15_crystal_ball]
EARTH = [ea1_claim, ea2_globe, ea3_volcano, ea4_quake, ea5_mole, ea6_shovel, ea7_fishing, ea8_mitt, ea9_hoop,
         ea10_pickaxe, ea11_strata, ea12_mushroom, ea13_magnet, ea14_pottery, ea15_map]
CONCEALED = [cp1_peek, cp2_padlocks, cp3_ninja, cp4_wax_letter, cp5_eyes, cp6_top_hat, cp7_self_draw, cp8_shades,
             cp9_periscope, cp10_keyhole, cp11_eggs, cp12_shadow_play, cp13_invisible_ink, cp14_xray,
             cp15_fortune_cookies]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(HEAVEN, 16, f'{out}/heavenly.png')
    s2.sheet(EARTH, 16, f'{out}/earthly.png')
    s2.sheet(CONCEALED, 16, f'{out}/concealed.png')
