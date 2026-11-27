"""Legendary badges, group 2: Big Three Dragons, All Green, Nine Gates. 15 separate ideas per hand, 16 frames.

Run:  python3 -I tools/legendary3.py <out_dir>
Most designs centre on column 15 of a 31-px grid (column 31 empty), like the approved badges.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites as sp  # noqa: E402
import sprites2 as s2  # noqa: E402
from legendary import DA  # noqa: E402
from legendary import face, face_w, tile  # noqa: E402

SAN = s2.SAN
JIU = s2.JIU
YUAN = ['.#######.', '.........', '#########', '...#.#...', '...#.#...', '..#..#...', '..#..#..#', '.#...#..#',
        '#....####']
DRAGONS = ['Z', 'F', 'B']
DCOL = {'Z': 'R', 'F': 'G', 'B': 'B'}


def glyph(c, rows, x, y, col, k=1):
    for j, row in enumerate(rows):
        for i, b in enumerate(row):
            if b == '#':
                c.rect(x + i * k, y + j * k, k, k, col)


def letter(c, code, cx, y, col=None, k=1):
    face(c, code, cx - face_w(code, k) // 2, y, k, col)


def digit(c, n, cx, y, col, k=1):
    s2.text(c, str(n), cx - s2.text_w(str(n), k) // 2, y, col, k)


def ease(t):
    return t * t * (3 - 2 * t)


# ======================= BIG THREE DRAGONS 大三元 =======================
def bd1_traffic(c, f):  # a traffic light: red 中, green 發, white 白 light one after another
    c.box(9, 0, 13, 31, 'N')
    for i, code in enumerate(DRAGONS):
        cy = 5 + i * 10
        lit = f >= 1 + 4 * i
        c.rect(10, cy - 5, 11, 1, 'n')
        if f >= 12 and (f + i) % 2 == 0:
            c.ring(15, cy, 4.5, 'Y')
        c.disc(15, cy, 4, ('R', 'G', 'W')[i] if lit else 'D')
        if lit:
            letter(c, code, 15, cy - 2, 'W' if code != 'B' else 'B')


def bd2_podium(c, f):  # the three top scholars (三元) jump onto a winners' podium: 白 third, 發 second, 中 first
    c.rect(2, 22, 9, 9, 'S')
    c.rect(11, 17, 9, 14, 'W')
    c.rect(20, 25, 9, 6, 's')
    digit(c, 2, 6, 24, 'W')
    digit(c, 1, 15, 20, 'Y')
    digit(c, 3, 24, 26, 'W')
    plan = [('B', 21, 15, 0), ('F', 3, 12, 4), ('Z', 12, 7, 8)]
    for code, x, top, t0 in plan:
        if f < t0:
            continue
        k = min(f - t0, 3)
        y = top + [16, 4, -3, 0][k]
        tile(c, x, y, 7, 10, code, edge='Y' if code == 'Z' and f >= 12 and f % 2 == 0 else 'K')
    if f >= 12:
        for (x, y) in ((4, 3), (26, 5), (15, 1)):
            c.px(x, y + (f % 3), ('R', 'G', 'Y')[(x + f) % 3])


def bd3_dragon_dance(c, f):  # a dancing dragon whose body is three pungs: red, green and white scales
    for k in range(9, -1, -1):
        x = 25 - k * 2.4
        y = 16 + 6 * math.sin((f / 16) * 2 * math.pi * 2 - k * 0.7)
        if k == 0:
            hx, hy = round(x), round(y)
            c.rect(hx - 2, hy - 3, 6, 6, 'R')
            c.rect(hx + 4, hy - 1, 2, 3, 'R')
            c.px(hx + 1, hy - 2, 'W')
            c.px(hx + 2, hy - 2, 'K')
            c.px(hx - 2, hy - 5, 'Y')
            c.px(hx - 1, hy - 4, 'Y')
            c.px(hx + 5, hy + 2, 'Y')
        else:
            col = ['R', 'G', 'W'][(k - 1) // 3]
            c.disc(round(x), round(y), 2.6, 'K')
            c.disc(round(x), round(y), 1.8, col)
    c.rect(1, 30, 29, 1, 's')


def bd4_candles(c, f):  # three candles, red, green and white, are lit one by one
    c.rect(1, 29, 29, 2, 'o')
    for i, code in enumerate(DRAGONS):
        x = 2 + i * 10
        body = ('R', 'G', 'v')[i]
        c.rect(x, 13, 7, 16, body)
        c.rect(x, 13, 1, 16, 'W' if i < 2 else 'w')
        letter(c, code, x + 3, 19, 'y' if code != 'B' else None)
        c.rect(x + 3, 11, 1, 2, 'K')
        if f >= 1 + 4 * i:
            h = [3, 4, 3, 2][(f + i) % 4]
            c.rect(x + 2, 11 - h, 3, h, 'O')
            c.rect(x + 3, 12 - h, 1, h - 1, 'y')


def bd5_pie(c, f):  # a circle fills like a pie: a red third, a green third, a white third
    sweep = min(f + 1, 12) / 12 * 360
    for x in range(1, 30):
        for y in range(1, 30):
            dx, dy = x - 15, y - 15
            if dx * dx + dy * dy <= 13.5 ** 2:
                a = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
                if a <= sweep:
                    c.px(x, y, ('R', 'G', 'W')[int(a // 120)])
                else:
                    c.px(x, y, 'N')
    c.ring(15, 15, 14, 'K')
    for i, (code, (cx, cy)) in enumerate(zip(DRAGONS, [(21, 9), (21, 19), (8, 13)])):
        if sweep >= 120 * (i + 1):
            letter(c, code, cx, cy, 'W' if code != 'B' else 'B')
    for a in (0, 120, 240):
        r = math.radians(a)
        if sweep >= a:
            c.line(15, 15, round(15 + 13 * math.sin(r)), round(15 - 13 * math.cos(r)), 'K')
    if f >= 12:
        c.sparkle(28, 28, [1, 2][f % 2])


def bd6_spin(c, f):  # three tiles spin like coins and stop one by one on 中, 發, 白
    for i, code in enumerate(DRAGONS):
        x0 = 1 + i * 10
        stop = 4 + 3 * i
        if f >= stop:
            w, back = 10, False
        else:
            w = [10, 6, 2, 6][(f + i) % 4]
            back = (f + i) % 4 in (2, 3)
        x = x0 + (10 - w) // 2
        c.rect(x, 9, w, 14, 'K')
        if w > 2:
            c.rect(x + 1, 10, w - 2, 12, 'G' if back else 'W')
            if not back:
                c.rect(x + 1, 21, w - 2, 1, 'G')
        if w == 10 and not back:
            letter(c, code, x0 + 5, 11, None, 2) if code != 'B' else letter(c, code, x0 + 5, 11, None, 2)
        if f >= stop and f >= 13 and f % 2:
            c.rect(x0, 9, 10, 1, 'Y')
            c.rect(x0, 22, 10, 1, 'Y')


def bd7_fireworks(c, f):  # three rockets go up and burst red, green and white; each burst leaves its dragon tile
    for i, code in enumerate(DRAGONS):
        cx = 4 + i * 11
        t = f - 4 * i
        col = ('R', 'G', 'W')[i]
        if t < 0:
            continue
        if t < 2:
            y = 28 - t * 8
            c.rect(cx, y, 1, 3, 'y')
            c.px(cx, y + 3, 'O')
        elif t < 4:
            r = 3 + (t - 2) * 3
            for k in range(8):
                a = k * math.pi / 4
                c.px(round(cx + r * math.cos(a)), round(10 + r * math.sin(a)), col)
                c.px(round(cx + (r - 1) * math.cos(a)), round(10 + (r - 1) * math.sin(a)), 'y')
        else:
            tile(c, cx - 3, 5, 7, 10, code, edge='Y' if f >= 13 and f % 2 else 'K')
    c.rect(0, 30, 31, 1, 's')


def bd8_light_mix(c, f):  # red, green and blue light overlap; where all three meet the light is white: 白
    spots = [((10, 11), 'R', 1), ((20, 11), 'G', 4), ((15, 20), 'B', 7)]
    mix = {frozenset('R'): 'R', frozenset('G'): 'G', frozenset('B'): 'B', frozenset('RG'): 'Y',
           frozenset('RB'): 'P', frozenset('GB'): 'C', frozenset('RGB'): 'W'}
    for x in range(32):
        for y in range(32):
            on = frozenset(col for (cx, cy), col, t in spots if f >= t and (x - cx) ** 2 + (y - cy) ** 2 <= 72)
            if on:
                c.px(x, y, mix[on])
    if f >= 10:
        letter(c, 'B', 15, 12, 'b')
        letter(c, 'Z', 7, 6, 'W')
        letter(c, 'F', 23, 6, 'K')
    if f >= 12:
        c.sparkle(15, 29, [1, 2][f % 2])


def cup(c, cx, y):
    for j in range(10):
        w = 7 + j // 3 * 1
        c.rect(cx - w // 2, y + j, w + (w % 2 == 0), 1, 'o')
    c.rect(cx - 2, y, 5, 1, 't')
    c.rect(cx - 5, y + 9, 11, 1, 't')


def bd9_shell_game(c, f):  # three cups shuffle, then lift one by one to show 中, 發, 白
    homes = [4, 15, 26]
    order = [0, 1, 2]
    xs = list(homes)
    if f in (1, 2):
        t = (f) / 3
        xs = [homes[0] + (homes[1] - homes[0]) * t, homes[1] - (homes[1] - homes[0]) * t, homes[2]]
    elif f in (3, 4):
        t = (f - 2) / 3
        xs = [homes[0], homes[1] + (homes[2] - homes[1]) * t, homes[2] - (homes[2] - homes[1]) * t]
    del order
    c.rect(0, 29, 31, 1, 'g')
    for i, code in enumerate(DRAGONS):
        lift = 0
        t0 = 6 + 3 * i
        if f >= t0:
            lift = min((f - t0 + 1) * 6, 12)
            tile(c, homes[i] - 3, 19, 7, 10, code, edge='Y' if f >= 14 else 'K')
        cup(c, round(xs[i]), 19 - lift)


def bd10_paint(c, f):  # three paint pots tip; red, green and blue paint pours down and paints each dragon
    for i, code in enumerate(DRAGONS):
        x = 1 + i * 11
        t = f - 4 * i
        col = DCOL[code]
        tip = 0 if t < 0 else min(t, 1)
        c.rect(x + tip, 1 + tip, 7, 6, 'S')
        c.rect(x + 1 + tip, 1 + tip, 5, 2, col)
        tile(c, x, 19, 7, 10, code, up=True)
        if t < 1:
            c.rect(x + 1, 20, 5, 7, 'W')
        elif t == 1:
            c.rect(x + 3, 8, 1, 11, col)
            c.rect(x + 1, 20, 5, 7, 'W')
        elif t == 2:
            c.rect(x + 3, 12, 1, 7, col)
            c.rect(x + 1, 23, 5, 4, 'W')
        if t >= 3 and f >= 14:
            c.rect(x, 19, 7, 1, 'Y')
    c.rect(0, 30, 31, 1, 's')


def bd11_gacha(c, f):  # a capsule machine drops three capsules, red, green and white; each opens to a dragon tile
    c.disc(15, 9, 8, 'C')
    c.ring(15, 9, 8, 'S')
    for (x, y, col) in ((12, 11, 'R'), (17, 12, 'G'), (14, 6, 'W'), (19, 8, 'R'), (10, 7, 'G')):
        c.disc(x, y, 2, col)
    c.rect(9, 17, 13, 9, 'R')
    c.rect(13, 20, 5, 3, 'K')
    c.rect(9, 26, 13, 2, 'r')
    knob = f % 4
    c.rect(19, 19, 2, 2, 'Y' if knob < 2 else 'O')
    for i, code in enumerate(DRAGONS):
        t = f - 4 * i
        x = [1, 24, 1][i]
        y = [9, 9, 21][i]
        if t < 0:
            continue
        if t < 2:
            c.disc(15, 23 + t * 2, 2, ('R', 'G', 'W')[i])
        else:
            tile(c, x, y if i < 2 else 21, 7, 10, code)
    c.rect(1, 31, 29, 0, 'o')


def bd12_wipe(c, f):  # one big tile; a colour wipe sweeps across and changes it to the next dragon
    step = f // 5 if f < 15 else 2
    code = DRAGONS[min(step, 2)]
    c.box(7, 3, 17, 25, 'W')
    c.rect(8, 25, 15, 2, 'G')
    letter(c, code, 15, 10, None, 2)
    ph = f % 5
    if f < 14 and ph in (3, 4):
        x = 8 + (ph - 3) * 8
        nxt = DCOL[DRAGONS[min(step + 1, 2)]]
        c.rect(x, 4, 7, 21, nxt)
    if f >= 13:
        c.sparkle(4, 5, [2, 1][f % 2])
        c.sparkle(27, 26, [1, 2][f % 2])


def bd13_windows(c, f):  # three arched stained-glass windows fill with red, green and white light from the bottom
    for i, code in enumerate(DRAGONS):
        x = 1 + i * 10
        level = max(0, min(f - 4 * i + 1, 4)) / 4
        top = 4
        for y in range(top, 29):
            for xx in range(x, x + 9):
                r = 4.5
                if y < top + 4 and (xx - (x + 4)) ** 2 + (y - (top + 4)) ** 2 > r * r:
                    continue
                filled = y >= 29 - (29 - top) * level
                c.px(xx, y, (('R', 'G', 'v')[i] if filled else 'N'))
        c.rect(x + 4, top, 1, 25, 'K')
        c.rect(x, 16, 9, 1, 'K')
        if level >= 1:
            letter(c, code, x + 4, 20, 'W' if code != 'B' else 'B')
    c.rect(0, 29, 31, 2, 'S')


def bd14_juggle(c, f):  # 中, 發 and 白 are juggled in a fountain over two hands
    for i, code in enumerate(DRAGONS):
        u = ((f + i * 16 / 3) % 16) / 16
        if u < 0.6:
            t = u / 0.6
            x = 5 + 20 * t
            y = 24 - 80 * t * (1 - t)
        else:
            t = (u - 0.6) / 0.4
            x = 25 - 20 * t
            y = 24
        tile(c, round(x) - 3, round(y) - 5, 7, 10, code)
    c.rect(2, 28, 6, 2, 'T')
    c.rect(23, 28, 6, 2, 'T')


def bd15_plaque(c, f):  # a hanging plaque reads 大三元; three dragon charms swing below it
    c.line(4, 0, 4, 2, 's')
    c.line(26, 0, 26, 2, 's')
    c.box(0, 2, 31, 13, 'r')
    for i, g in enumerate([DA, SAN, YUAN]):
        glyph(c, g, 1 + i * 10, 4, 'Y' if f >= 2 + 3 * i else 'o')
    for i, code in enumerate(DRAGONS):
        cx = 5 + i * 10
        sw = [0, 1, 0, -1][(f // 2 + i) % 4]
        c.line(cx, 15, cx + sw, 18, 's')
        tile(c, cx + sw - 3, 19, 7, 10, code, edge='Y' if f >= 11 + i else 'K')


# ======================= ALL GREEN 绿一色 =======================
BAM = {2: [(2, 0), (2, 4)], 3: [(2, 0), (0, 4), (4, 4)], 4: [(0, 0), (4, 0), (0, 4), (4, 4)],
       6: [(0, 0), (2, 0), (4, 0), (0, 4), (2, 4), (4, 4)], 8: [(0, 0), (1, 0), (3, 0), (4, 0), (0, 4), (1, 4), (3, 4), (4, 4)]}


def bam(c, x, y, n, col='G'):
    """Bamboo sticks inside a 5x7 face area at (x, y)."""
    for sx, sy in BAM[n]:
        c.rect(x + sx, y + sy, 1, 3, col)


def btile(c, x, y, n, col='G', edge='K'):
    """A 7x10 tile with an all-green face: a bamboo number, or 'F' for the green dragon."""
    c.rect(x, y, 7, 10, edge)
    c.rect(x + 1, y + 1, 5, 8, 'W')
    c.rect(x + 1, y + 8, 5, 1, 'G')
    if n == 'F':
        face(c, 'F', x + 2, y + 2, 1, col)
    else:
        bam(c, x + 1, y + 1, n, col)


GREEN = [2, 3, 4, 6, 8, 'F']


def ag1_bamboo(c, f):  # three bamboo stalks grow segment by segment and put out leaves
    for i, (x, h, t0) in enumerate(((5, 7, 0), (14, 9, 2), (23, 8, 1))):
        segs = max(0, min(f - t0 + 1, h)) if f < 12 else h
        for s in range(segs):
            y = 29 - (s + 1) * 3
            c.rect(x, y, 3, 3, 'G')
            c.rect(x, y, 1, 3, 'L')
            c.rect(x, y + 2, 3, 1, 'g')
            if s % 2 == 1 and s < segs - 1:
                side = 1 if (s // 2 + i) % 2 else -1
                lx = x + (3 if side > 0 else -1)
                c.line(lx, y + 1, lx + side * 4, y - 1, 'L')
                c.line(lx, y + 2, lx + side * 3, y + 1, 'G')
    c.rect(0, 29, 31, 2, 'g')
    if f >= 12:
        c.sparkle(15, 2, [1, 2][f % 2])


def ag2_jade(c, f):  # a jade tile; 發 is carved into it line by line, then a shine sweeps across
    c.box(8, 3, 16, 25, 'L', edge='g')
    c.rect(9, 4, 14, 1, 'C')
    rows, _ = __import__('legendary').SMALL['F']
    shown = min(f, 5)
    for j, row in enumerate(rows):
        if j < shown:
            for i, b in enumerate(row):
                if b == '#':
                    c.rect(13 + i * 2, 9 + j * 2, 2, 2, 'g')
    if f >= 7:
        sx = 4 + (f - 7) * 4
        for k in range(8):
            for dx in (0, 1):
                x, y = sx + k + dx, 26 - k * 3
                for yy in (y, y + 1, y + 2):
                    if c.p.get((x, yy)) in ('L', 'C'):
                        c.px(x, yy, 'W')


def ag3_panda(c, f):  # a panda munches a bamboo stalk; the stalk gets shorter bite by bite
    c.disc(11, 22, 8, 'W')
    c.rect(3, 26, 17, 5, 'W')
    c.rect(4, 28, 5, 3, 'K')
    c.rect(14, 28, 5, 3, 'K')
    c.disc(11, 12, 7, 'W')
    c.disc(6, 6, 2.5, 'K')
    c.disc(16, 6, 2.5, 'K')
    c.rect(7, 10, 3, 3, 'K')
    c.rect(13, 10, 3, 3, 'K')
    c.px(8, 11, 'W')
    c.px(14, 11, 'W')
    c.rect(10, 14, 3, 1, 'K')
    chew = f % 2
    c.rect(10, 16 + chew, 3, 1, 'K')
    bite = min(f // 3, 4)
    length = 14 - bite * 3
    for k in range(length):
        x, y = 17 + k, 17 - k
        c.rect(x, y, 2, 2, 'G')
        if k % 4 == 3:
            c.px(x, y, 'g')
    if length > 4:
        c.line(17 + length - 2, 17 - length + 2, 17 + length + 2, 17 - length + 1, 'L')
    c.disc(17, 19, 2, 'K')
    if f % 3 == 1:
        c.px(19, 14, 'L')
        c.px(21, 15, 'L')


def ag4_frog(c, f):  # a frog hops along five lily pads; each pad shows its bamboo number as it lands
    pads = [3, 9, 15, 21, 27]
    nums = [2, 3, 4, 6, 8]
    for x in range(0, 31, 3):
        c.px(x + (f % 3), 27, 'B')
        c.px(x + 1 - (f % 3) + 1, 30, 'b')
    hop = min(f // 3, 4)
    ph = f % 3
    for i, px in enumerate(pads):
        c.rect(px - 2, 24, 5, 2, 'G')
        c.px(px, 24, 'g')
        if i <= hop:
            digit(c, nums[i], px, 4, 'L' if f < 13 else ('y' if f % 2 else 'L'))
    if f >= 12 or ph == 0:
        fx, fy = pads[hop], 19
    else:
        j = min(hop + 1, 4)
        t = ph / 3
        fx = pads[hop] + (pads[j] - pads[hop]) * t
        fy = 19 - 7 * math.sin(math.pi * t)
    fx, fy = round(fx), round(fy)
    c.rect(fx - 3, fy + 1, 7, 4, 'L')
    c.rect(fx - 2, fy, 2, 1, 'L')
    c.rect(fx + 1, fy, 2, 1, 'L')
    c.px(fx - 2, fy, 'K')
    c.px(fx + 2, fy, 'K')
    c.rect(fx - 2, fy + 3, 5, 1, 'G')
    c.px(fx - 3, fy + 5, 'G')
    c.px(fx + 3, fy + 5, 'G')

def ag5_watering(c, f):  # a watering can moves along the tiles; each one turns green under the water
    xs = [1 + i * 5 for i in range(6)]
    under = min(f * 6 // 12, 6)
    for i, x in enumerate(xs):
        green = i < under
        c.rect(x, 19, 5, 10, 'K')
        c.rect(x + 1, 20, 3, 8, 'W')
        col = 'G' if green else 'w'
        if GREEN[i] == 'F':
            face(c, 'F', x + 1, 21, 1, col)
        else:
            n = GREEN[i]
            for (sx, sy) in BAM[n]:
                c.rect(x + 1 + min(sx, 2), 21 + sy, 1, 3, col)
    if f < 12:
        cx = xs[min(under, 5)] + 2
        c.rect(cx - 2, 5, 7, 5, 'S')
        c.rect(cx - 1, 4, 5, 1, 's')
        c.line(cx - 2, 7, cx - 5, 10, 'S')
        c.rect(cx + 5, 6, 2, 1, 's')
        for k in range(3):
            c.px(cx - 5 + k, 12 + ((f + k) % 3) * 2, 'C')
    else:
        c.sparkle(15, 8, [1, 2][f % 2])


def ag6_inchworm(c, f):  # a green inchworm crawls across a leaf, arching its back with each step
    for x in range(1, 30):
        h = 4 - abs(x - 15) / 4
        c.rect(x, round(25 - h), 1, round(2 * h) + 1, 'g')
    c.line(1, 25, 29, 25, 'G')
    base = 2 + (f // 4) * 6
    ph = f % 4
    arch = [0, 3, 5, 2][ph]
    span = [10, 7, 5, 8][ph]
    tail = base + (10 - span if ph >= 2 else 0)
    for k in range(6):
        t = k / 5
        x = tail + span * t
        y = 21 - arch * math.sin(math.pi * t)
        c.disc(round(x), round(y), 1.6, 'L')
    hx = round(tail + span)
    c.px(hx + 1, 20, 'K')
    c.px(hx + 1, 18, 'L')


def ag7_raft(c, f):  # a bamboo raft floats on the river under a little 發 sail
    bob = [0, 0, 1, 1][f % 4]
    for x in range(0, 31):
        y = 27 + round(math.sin((x + f * 2) / 3))
        c.rect(x, y, 1, 32 - y, 'b')
        c.px(x, y, 'B')
    for k in range(6):
        c.rect(3, 19 + bob + 0, 25, 1, 'K') if k == 0 else None
    for x in range(4, 27, 3):
        c.rect(x, 20 + bob, 3, 4, 'G')
        c.rect(x, 20 + bob, 1, 4, 'L')
        c.px(x + 1, 21 + bob, 'g')
    c.rect(15, 3 + bob, 1, 17, 'o')
    btile(c, 16, 6 + bob, 'F', edge='Y' if f >= 12 and f % 2 == 0 else 'K')


def ag8_tea(c, f):  # a teapot pours green tea into a cup marked 發; steam rises when it is full
    tip = min(f, 3)
    c.disc(9, 9 + 0, 6, 'G')
    c.rect(4, 9, 11, 5, 'G')
    c.rect(7, 2, 5, 2, 'g')
    c.line(14, 9, 18 + tip, 6 + tip, 'G')
    c.line(14, 10, 18 + tip, 7 + tip, 'G')
    c.rect(2, 8, 2, 4, 'g')
    level = max(0, min(f - 3, 8))
    if 3 <= f < 12:
        c.rect(19 + tip, 8 + tip, 1, 22 - (8 + tip) - level, 'L')
    c.rect(15, 18, 11, 1, 'K')
    for j in range(10):
        w = 11 - (j // 4) * 1 * 2 // 2
        c.rect(15 + (11 - w) // 2, 19 + j, w, 1, 'W')
    if level:
        c.rect(16, 28 - min(level, 8), 9, min(level, 8), 'L')
    face(c, 'F', 19, 21, 1, 'g')
    c.rect(26, 21, 2, 4, 'W')
    c.rect(14, 29, 13, 1, 'w')
    if f >= 12:
        for k in range(2):
            y = 15 - ((f + k * 2) % 4)
            c.px(18 + k * 5, y, 'w')
            c.px(19 + k * 5, y - 1, 'w')


def ag9_battery(c, f):  # a battery charges; each bar is a bamboo tile, and the last bar is 發
    c.box(1, 8, 27, 16, 'n', edge='S')
    c.rect(28, 12, 2, 8, 'S')
    n = min(f // 2 + 1, 6)
    for i in range(6):
        x = 3 + i * 4
        if i < n:
            c.rect(x, 10, 3, 12, 'G' if i < 5 else 'L')
            if i < 5:
                c.rect(x + 1, 11, 1, 10, 'L')
            else:
                face(c, 'F', x, 13, 1, 'g')
    if f >= 12:
        c.sparkle(15, 4, [1, 2][f % 2])
        c.rect(1, 8, 27, 1, 'L' if f % 2 == 0 else 'S')


def ag10_turtle(c, f):  # a green turtle walks along carrying a 發 tile on its shell
    x = -14 + f * 3 if f < 10 else 16
    step = f % 2
    for lx in (x + 2, x + 10):
        c.rect(lx + step, 27, 3, 3, 'L')
    c.rect(x + 14, 22, 4, 4, 'L')
    c.px(x + 16, 23, 'K')
    for j in range(7):
        w = [8, 11, 13, 14, 14, 14, 14][j]
        c.rect(x + 8 - w // 2, 20 + j, w, 1, 'G' if (j % 3) else 'g')
    btile(c, x + 4, 10, 'F', edge='Y' if f >= 12 and f % 2 == 0 else 'K')
    c.rect(0, 30, 31, 1, 'g')


def ag11_sprout(c, f):  # a seed in a pot sprouts, grows leaves, and opens a 發 tile like a flower
    for j in range(7):
        w = 13 - j // 2
        c.rect(15 - w // 2, 24 + j, w, 1, 'o' if j else 't')
    h = min(f * 2, 12)
    if h:
        c.rect(15, 24 - h, 1, h, 'G')
    if f >= 3:
        c.line(15, 20, 11, 17, 'L')
        c.line(15, 21, 11, 18, 'G')
    if f >= 5:
        c.line(16, 18, 20, 15, 'L')
        c.line(16, 19, 20, 16, 'G')
    if f >= 7:
        grow = min(f - 6, 3)
        if grow < 3:
            c.disc(15, 10, grow + 1, 'L')
        else:
            btile(c, 12, 2, 'F', edge='Y' if f >= 12 and f % 2 == 0 else 'K')


def ag12_snake(c, f):  # a green snake slithers across; its bands are bamboo-green and its tongue flicks
    pts = []
    for k in range(14):
        x = 27 - k * 2 + (f % 4) * 0
        y = 16 + 6 * math.sin((k * 0.6) - f * 2 * math.pi / 8)
        pts.append((x, y))
    for k, (x, y) in enumerate(reversed(pts)):
        c.disc(round(x), round(y), 2.2, 'G' if (len(pts) - 1 - k) % 3 else 'L')
    hx, hy = round(pts[0][0]), round(pts[0][1])
    c.rect(hx, hy - 2, 4, 4, 'G')
    c.px(hx + 2, hy - 1, 'K')
    if f % 4 < 2:
        c.px(hx + 4, hy, 'R')
        c.px(hx + 5, hy, 'R')


def ag13_balloon(c, f):  # a green balloon marked 發 blows up, then floats and bobs
    r = [2, 4, 6, 8, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10][f]
    rise = 0 if f < 6 else [0, 1, 2, 2, 1, 0, -1, 0, 1, 2][f - 6]
    cy = 13 - rise
    c.line(15, cy + r, 15 + (1 if f % 2 else 0), 31, 's')
    c.disc(15, cy, r, 'G')
    c.disc(15 - r // 3, cy - r // 3, max(r // 4, 1), 'L')
    if r >= 8:
        face(c, 'F', 12, cy - 4, 2, 'W') if False else letter(c, 'F', 15, cy - 4, 'W', 2)
    c.rect(14, cy + r, 3, 1, 'g')


def ag14_frame(c, f):  # bamboo poles grow around a 發 tile and frame it, with leaves at the corners
    btile(c, 12, 11, 'F', edge='Y' if f >= 13 and f % 2 else 'K')
    poles = [(4, 4, 23, 3, 'h'), (24, 4, 3, 23, 'v'), (4, 24, 23, 3, 'h'), (4, 4, 3, 23, 'v')]
    for i, (x, y, w, h, d) in enumerate(poles):
        t = max(0, min((f - 3 * i + 1) / 3, 1))
        if not t:
            continue
        if d == 'h':
            ww = round(w * t)
            xx = x if i == 0 else x + w - ww
            c.rect(xx, y, ww, h, 'G')
            c.rect(xx, y, ww, 1, 'L')
            for k in range(xx + 5, xx + ww, 6):
                c.rect(k, y, 1, h, 'g')
        else:
            hh = round(h * t)
            yy = y if i == 1 else y + h - hh
            c.rect(x, yy, w, hh, 'G')
            c.rect(x, yy, 1, hh, 'L')
            for k in range(yy + 5, yy + hh, 6):
                c.rect(x, k, w, 1, 'g')
    if f >= 12:
        for (x, y, s) in ((2, 2, -1), (28, 2, 1), (28, 28, 1), (2, 28, -1)):
            c.line(x, y, x + 2 * s, y - 2 if y < 15 else y + 2, 'L')


def ag15_flip_grid(c, f):  # six tiles flip face up one by one: 2, 3, 4, 6, 8 bamboo and 發. All green.
    for i, n in enumerate(GREEN):
        x = 3 + (i % 3) * 9
        y = 4 + (i // 3) * 13
        up = f >= 1 + 2 * i
        if up:
            btile(c, x, y, n, edge='Y' if f >= 13 and f % 2 == 0 else 'K')
        else:
            c.rect(x, y, 7, 10, 'K')
            c.rect(x + 1, y + 1, 5, 8, 'G')
            c.rect(x + 1, y + 1, 5, 1, 'L')


# ======================= NINE GATES 九莲宝灯 =======================
def lotus_lamp(c, cx, y, lit):
    """A 9-wide lotus lamp; y is the top of the petals."""
    petal = 'P' if lit else 'w'
    tipc = 'R' if lit else 'S'
    for dx in (-4, -2, 0, 2, 4):
        c.px(cx + dx, y + (0 if dx == 0 else 1 if abs(dx) == 2 else 2), tipc)
    c.rect(cx - 1, y + 1, 3, 2, petal)
    c.rect(cx - 3, y + 2, 7, 1, petal)
    c.rect(cx - 4, y + 3, 9, 1, petal)
    c.rect(cx - 3, y + 4, 7, 1, petal)
    c.rect(cx - 2, y + 5, 5, 1, 'G')
    if lit:
        c.px(cx, y - 1, 'y')
        c.rect(cx, y - 3, 1, 2, 'O')
        c.px(cx, y - 4, 'y')

def ng1_lamps(c, f):  # nine lotus lamps in a 3x3 grid light one by one
    for i in range(9):
        cx = 5 + (i % 3) * 10
        y = 4 + (i // 3) * 10
        lotus_lamp(c, cx, y, f >= i + 1)
        if f >= 12 and (i + f) % 3 == 0:
            c.px(cx - 1, y - 2, 'y')
            c.px(cx + 1, y - 2, 'y')


def ng2_tunnel(c, f):  # a tunnel of nine gates; light runs inward gate by gate, then 九 glows at the end
    for k in range(9):
        lit = f >= k + 1
        col = ('Y' if k % 2 == 0 else 'O') if lit else ('r' if k % 2 == 0 else 't')
        x, y = k, k
        w = 31 - 2 * k
        c.rect(x, y, w, 1, col)
        c.rect(x, y, 1, 32 - 2 * k, col)
        c.rect(x + w - 1, y, 1, 32 - 2 * k, col)
    c.rect(9, 9, 13, 14, 'n')
    glyph(c, JIU, 12, 12, 'y' if f >= 10 else 's')


def ng3_lotus(c, f):  # a lotus opens petal by petal, nine petals in all, then 九 shows in its heart
    for x in range(31):
        c.px(x, 27 + (1 if (x + f) % 6 < 3 else 0), 'B')
    for i in range(9):
        if f < i:
            continue
        a = math.radians(180 - i * 22.5)
        grow = min(f - i + 1, 2) / 2
        L = 12 * grow
        for t in range(1, int(L) + 1):
            w = 2 if 2 < t < L - 2 else 1
            x = 15 + t * math.cos(a)
            y = 24 - t * math.sin(a)
            c.disc(round(x), round(y), w * 0.8, 'P' if i % 2 else 'R')
    c.disc(15, 23, 3, 'y')
    if f >= 10:
        glyph(c, JIU, 12, 13, 'W') if False else None
        c.rect(12, 21, 7, 4, 'Y')
        digit(c, 9, 15, 20, 'r')
    if f >= 12:
        c.sparkle(26, 4, [1, 2][f % 2])


JIU_POINTS = [(1, 1), (3, 1), (5, 1), (2, 3), (2, 5), (1, 6), (5, 3), (5, 5), (6, 6)]


def ng4_fireflies(c, f):  # nine fireflies drift, gather and light up as the character 九
    rnd = random.Random(3)
    starts = [(rnd.randint(1, 29), rnd.randint(1, 29)) for _ in range(9)]
    t = ease(min(f / 9, 1))
    for i, (sx, sy) in enumerate(starts):
        gx, gy = 5 + JIU_POINTS[i][0] * 3, 5 + JIU_POINTS[i][1] * 3
        wob = (1 - t) * 2
        x = sx + (gx - sx) * t + wob * math.sin(f + i)
        y = sy + (gy - sy) * t + wob * math.cos(f * 1.3 + i)
        c.px(round(x), round(y), 'y')
        if (f + i) % 3:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c.px(round(x) + dx, round(y) + dy, 'O' if f >= 10 else 'L')
    if f >= 10:
        glyph(c, JIU, 5, 5, 'Y', k=3)
        for i in range(9):
            gx, gy = 5 + JIU_POINTS[i][0] * 3, 5 + JIU_POINTS[i][1] * 3
            c.px(gx + 1, gy + 1, 'W' if (f + i) % 2 else 'y')


def ng5_gate(c, f):  # tiles stack into pillars shaped 1-1-1, 2..8, 9-9-9; a roof lands, making a gate; 九 lights
    heights = [3, 1, 1, 1, 1, 1, 1, 1, 3]
    for i, h in enumerate(heights):
        if f < i:
            continue
        for k in range(h):
            x = 2 + i * 3
            y = 24 - k * 6
            c.rect(x, y, 3, 6, 'K')
            c.rect(x, y + 1, 3, 4, 'W' if (i + k) % 2 == 0 else 'v')
            c.px(x + 1, y + 2, 'R')
            c.px(x + 1, y + 3, 'R')
    c.rect(1, 30, 29, 1, 'o')
    if f >= 10:
        drop = [6, 2, 0][min(f - 10, 2)]
        ry = 10 - drop
        c.rect(0, ry, 31, 2, 'R')
        c.rect(2, ry - 1, 27, 1, 'r')
        c.px(0, ry - 1, 'R')
        c.px(30, ry - 1, 'R')
    if f >= 12:
        glyph(c, JIU, 12, 1, 'Y' if f % 2 == 0 else 'y')
        c.sparkle(15, 19, [2, 1][f % 2], 'y')


def ng6_pagoda(c, f):  # a nine-storey pagoda lights up floor by floor, from the ground to the top
    for k in range(9):
        w = 27 - k * 2
        x = 15 - w // 2
        y = 28 - k * 3
        lit = f >= k + 1
        c.rect(x, y, w, 1, 'g' if not lit else 'G')
        c.px(x - 1, y - 1, 'g' if not lit else 'G')
        c.px(x + w, y - 1, 'g' if not lit else 'G')
        c.rect(x + 2, y + 1, w - 4, 2, 'y' if lit else 'r')
        for wx in range(x + 3, x + w - 3, 3):
            c.px(wx, y + 1, 'r' if lit else 'D')
    c.rect(15, 0, 1, 4, 'Y' if f >= 10 else 'o')
    if f >= 12:
        c.sparkle(15, 1, [1, 2][f % 2])
    c.rect(0, 31, 31, 1, 'o')


def ng7_nine_dots(c, f):  # a big nine-of-dots tile; the dots light one by one, then the tile shines
    c.box(6, 2, 19, 27, 'W')
    c.rect(7, 26, 17, 2, 'G')
    cols = ['B', 'R', 'G']
    for i in range(9):
        r, k = i // 3, i % 3
        on = f >= i + 1
        c.disc(10 + k * 5, 7 + r * 7, 2, cols[r] if on else 'w')
        if on:
            c.px(9 + k * 5, 6 + r * 7, 'W')
    if f >= 11:
        c.sparkle(4, 4, [2, 1][f % 2])
        c.sparkle(27, 27, [1, 2][f % 2])


def ng8_abacus(c, f):  # an abacus counts 1 to 9, one bead pushed up on each of nine rods
    c.box(0, 4, 31, 25, 't', edge='o')
    c.rect(1, 11, 29, 1, 'o')
    for i in range(9):
        x = 3 + i * 3
        c.rect(x, 5, 1, 23, 's')
        up = f >= i + 1
        y = 12 if up else 24
        c.rect(x - 1, y, 3, 3, 'R' if up else 'T')
        c.px(x - 1, y, 'O' if up else 'v')
        c.rect(x - 1, 7, 3, 3, 'Y' if f >= 11 else 'T')


def ng9_archway(c, f):  # a red archway with the plaque 九; its doors swing open on golden light
    c.rect(1, 3, 29, 2, 'g')
    c.rect(0, 2, 2, 2, 'g')
    c.rect(29, 2, 2, 2, 'g')
    c.rect(3, 5, 25, 2, 'R')
    c.rect(4, 5, 3, 26, 'R')
    c.rect(24, 5, 3, 26, 'R')
    c.rect(11, 7, 9, 9, 'y')
    glyph(c, JIU, 12, 8, 'r')
    open_ = max(0, min((f - 4) / 6, 1))
    c.rect(7, 16, 17, 15, 'y' if open_ > 0 else 't')
    if open_ > 0:
        c.rect(12, 18, 7, 13, 'W')
    w = round(8 * (1 - open_)) + 1
    c.rect(7, 16, w, 15, 'r')
    c.rect(24 - w, 16, w, 15, 'r')
    if w > 2:
        c.px(7 + w - 2, 23, 'Y')
        c.px(24 - w + 1, 23, 'Y')
    c.rect(0, 31, 31, 1, 'S')
    if f >= 12:
        c.sparkle(15, 24, [1, 2][f % 2])


def ng10_koi(c, f):  # a koi leaps over the dragon gate; the gate glows once it is across
    for x in range(31):
        c.rect(x, 26 + (1 if (x + f) % 5 < 2 else 0), 1, 6, 'b')
    c.rect(19, 8, 2, 19, 'R')
    c.rect(27, 8, 2, 19, 'R')
    c.rect(17, 6, 14, 2, 'R' if f < 10 else 'Y')
    c.rect(18, 10, 12, 1, 'r')
    if f < 10:
        t = f / 9
        x = 3 + 24 * t
        y = 24 - 22 * 4 * t * (1 - t)
        fx, fy = round(x), round(y)
        c.rect(fx - 3, fy - 1, 6, 3, 'O')
        c.rect(fx - 3, fy - 1, 2, 3, 'W')
        c.px(fx + 1, fy - 1, 'K')
        c.rect(fx - 5, fy - 2, 2, 5, 'O')
    if f in (0, 1):
        c.sparkle(4, 25, 2, 'C')
    if 10 <= f <= 11:
        c.sparkle(26, 25, 2, 'C')
    if f >= 11:
        c.sparkle(24, 3, [1, 2][f % 2])


def ng11_vault(c, f):  # a round vault door; nine lights round its rim come on, then it swings open
    open_ = max(0, min((f - 10) / 4, 1))
    w = round(14 * (1 - open_))
    if open_ > 0:
        c.disc(15, 15, 13, 'y')
        glyph(c, JIU, 12, 12, 'r')
    for x in range(1, 30):
        for y in range(1, 30):
            if (x - 15) ** 2 + (y - 15) ** 2 <= 13.5 ** 2 and abs(x - 15) < w:
                c.px(x, y, 'S')
    if w > 4:
        c.ring(15, 15, 13, 's')
        c.disc(15, 15, 4, 's')
        c.disc(15, 15, 2, 'S')
        for i in range(9):
            a = -math.pi / 2 + i * 2 * math.pi / 9
            c.disc(round(15 + 10 * math.cos(a)), round(15 + 10 * math.sin(a)), 1, 'Y' if f >= i + 1 else 'N')
    if open_ >= 1:
        glyph(c, JIU, 12, 12, 'r')
        c.ring(15, 15, 13.5, 'o')


def ng12_sort(c, f):  # nine bars in a jumble sort themselves into a staircase 1 to 9
    start = [5, 2, 8, 1, 9, 3, 7, 4, 6]
    arr = start[:]
    steps = []
    for i in range(9):
        for j in range(8 - i):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                steps.append(arr[:])
    pick = steps[min(round(f / 11 * (len(steps) - 1)), len(steps) - 1)] if f < 12 else sorted(start)
    for i, v in enumerate(pick):
        x = 2 + i * 3
        h = v * 3
        lit = f >= 12
        c.rect(x, 29 - h, 2, h, ('Y' if lit else 'R') if v in (1, 9) else ('y' if lit else 'r'))
    c.rect(1, 29, 29, 1, 's')
    if f >= 12:
        c.sparkle(27, 2, [1, 2][f % 2])


def ng13_turning_lantern(c, f):  # a turning lantern: the numbers 1 to 9 pass round its glowing side
    c.rect(9, 1, 13, 2, 'o')
    c.rect(15, 0, 1, 1, 'o')
    c.rect(7, 3, 17, 22, 'R')
    c.rect(8, 4, 15, 20, 'O')
    c.rect(7, 25, 17, 2, 'o')
    c.rect(14, 27, 3, 4, 'Y')
    shift = f * 2
    for n in range(1, 10):
        x = 8 + ((n - 1) * 6 - shift) % 54 - 12
        if 8 <= x <= 20:
            digit(c, n, x + 1, 11, 'r' if 11 <= x <= 17 else 'R', 1)
            c.rect(x + 1, 12, 0, 0, 'r')
    for x in (8, 22):
        c.rect(x, 4, 1, 20, 'R')


def ng14_wait(c, f):  # the nine-sided wait: tiles 1 to 9 each drop into the winning slot, and every one wins
    n = min(f // 1 + 1, 9) if f < 9 else 9
    tile_n = (f % 9) + 1 if f < 9 else 9
    c.rect(1, 2, 29, 1, 's')
    c.rect(1, 2, 1, 22, 's')
    c.rect(29, 2, 1, 22, 's')
    c.box(8, 4, 15, 19, 'Y' if f < 9 else ('Y' if f % 2 else 'W'))
    c.rect(9, 5, 13, 17, 'W')
    c.rect(9, 20, 13, 1, 'G')
    digit(c, tile_n, 15, 6, 'K', 2)
    c.rect(11, 17, 9, 2, 'R')
    for i in range(9):
        c.rect(3 + i * 3, 27, 2, 2, 'Y' if i < n else 's')
    del n
    if f >= 9:
        c.sparkle(4, 6, [1, 2][f % 2])
        c.sparkle(26, 20, [2, 1][f % 2])


def ng15_bell(c, f):  # a temple bell is struck nine times; a dot marks each strike
    swing = [0, 1, 0, 0][f % 4] if f < 9 else 0
    for j in range(16):
        w = [5, 7, 9, 9, 11, 11, 11, 13, 13, 13, 15, 15, 15, 17, 17, 19][j]
        c.rect(15 - w // 2 + swing, 4 + j, w, 1, 'Y' if f < 9 and f % 1 == 0 and j in (6, 11) else 'o')
    c.rect(13 + swing, 2, 5, 2, 'o')
    c.rect(9 + swing, 10, 13, 1, 'Y')
    c.rect(7 + swing, 15, 17, 1, 'Y')
    log = 3 if f < 9 else 0
    c.rect(log - 2, 13, 4, 3, 'T')
    if f < 9:
        c.px(6, 11, 'y')
        c.px(4, 9, 'y')
    for i in range(9):
        c.px(3 + i * 3, 27, 'Y' if f >= i else 's')
        c.px(3 + i * 3, 28, 'Y' if f >= i else 's')
    if f >= 10:
        c.sparkle(26, 4, [1, 2][f % 2])


DRAGON_OPTS = [bd1_traffic, bd2_podium, bd3_dragon_dance, bd4_candles, bd5_pie, bd6_spin, bd7_fireworks, bd8_light_mix,
               bd9_shell_game, bd10_paint, bd11_gacha, bd12_wipe, bd13_windows, bd14_juggle, bd15_plaque]
GREEN_OPTS = [ag1_bamboo, ag2_jade, ag3_panda, ag4_frog, ag5_watering, ag6_inchworm, ag7_raft, ag8_tea, ag9_battery,
              ag10_turtle, ag11_sprout, ag12_snake, ag13_balloon, ag14_frame, ag15_flip_grid]
GATES_OPTS = [ng1_lamps, ng2_tunnel, ng3_lotus, ng4_fireflies, ng5_gate, ng6_pagoda, ng7_nine_dots, ng8_abacus,
              ng9_archway, ng10_koi, ng11_vault, ng12_sort, ng13_turning_lantern, ng14_wait, ng15_bell]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(DRAGON_OPTS, 16, f'{out}/bigdragons.png')
    s2.sheet(GREEN_OPTS, 16, f'{out}/allgreen.png')
    s2.sheet(GATES_OPTS, 16, f'{out}/ninegates.png')
