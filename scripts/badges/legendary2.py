"""Legendary badges, round 2: 30 separate ideas (10 per hand) for Great Winds, Small Four Winds, All Honors.

No template is shared between options. Run:  python3 -I tools/legendary2.py <out_dir>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites as sp  # noqa: E402
import sprites2 as s2  # noqa: E402
from legendary import DA, SI, XI, XIAO, ZI, YI, SE, face, face_w, tile  # noqa: E402

WINDS = ['E', 'S', 'W', 'N']


def glyph(c, rows, x, y, col):
    s2.glyph(c, rows, x, y, col)


def small(c, x, y, code, edge='K', up=True):
    """A 5x7 tile: 3x5 face with no margin, used where space is tight."""
    c.rect(x, y, 5, 7, edge)
    if up:
        c.rect(x + 1, y + 1, 3, 5, 'W')
        face(c, code, x + 1, y + 1)
    else:
        c.rect(x + 1, y + 1, 3, 5, 'G')


def letter(c, code, cx, y, col=None, k=1):
    """Draw a face centred on column cx (cx is the middle column for odd widths)."""
    w = face_w(code, k)
    face(c, code, cx - w // 2, y, k, col)


# ======================= GREAT WINDS 大四喜 =======================
def gw1_table(c, f):  # the four seats: a top-down table; each seat's wall is built, then its wind lights
    c.box(6, 6, 19, 19, 'G', edge='g')
    walls = [  # (x, y, w, h) bottom=E, right=S, top=W, left=N (seats run anticlockwise)
        (9, 21, 13, 2), (21, 9, 2, 13), (9, 8, 13, 2), (8, 9, 2, 13)]
    seats = [(15, 26), (28, 13), (15, 0), (2, 13)]
    for i, ((x, y, w, h), (lx, ly)) in enumerate(zip(walls, seats)):
        done = f >= 3 * i + 3
        part = 0 if f < 3 * i else (1.0 if done else (f - 3 * i + 1) / 3)
        if w > h:
            n = round(w * part)
            xs = range(x, x + n) if i != 2 else range(x + w - n, x + w)
            for xx in xs:
                c.rect(xx, y, 1, h, 'w' if (xx - x) % 3 == 2 else 'W')
        else:
            n = round(h * part)
            ys = range(y + h - n, y + h) if i == 1 else range(y, y + n)
            for yy in ys:
                c.rect(x, yy, w, 1, 'w' if (yy - y) % 3 == 2 else 'W')
        letter(c, WINDS[i], lx, ly, 'Y' if done else 's')
    if f >= 12:
        c.sparkle(15, 15, [1, 2][f % 2])


def gw2_gusts(c, f):  # four gusts each blow a wind tile in from its own side
    slots = [(1, 1), (17, 1), (17, 17), (1, 17)]
    dirs = [(-1, 0), (0, -1), (1, 0), (0, 1)]
    for i, ((x, y), (dx, dy)) in enumerate(zip(slots, dirs)):
        if f < 3 * i:
            continue
        step = min(f - 3 * i, 2)
        off = [12, 5, 0][step]
        tx, ty = x + dx * off, y + dy * off
        if off:
            for k in range(3):
                if dx:
                    c.rect(tx - 6 if dx < 0 else tx + 15, ty + 3 + k * 4, 5, 1, 'S')
                else:
                    c.rect(tx + 3 + k * 4, ty - 6 if dy < 0 else ty + 15, 1, 5, 'S')
        gold = f >= 12 and f % 2 == 0
        c.rect(tx, ty, 14, 14, 'Y' if gold else 'K')
        c.rect(tx + 1, ty + 1, 12, 12, 'W')
        c.rect(tx + 1, ty + 12, 12, 1, 'G')
        face(c, WINDS[i], tx + (14 - face_w(WINDS[i], 2)) // 2, ty + 2, 2)
    if f >= 12:
        c.sparkle(15, 15, [2, 1][f % 2])


def gw3_pinwheel(c, f):  # a pinwheel spins in the wind, slows, stops; a wind lights on each blade
    cx, cy = 15, 13
    turn = [0, 50, 95, 135, 165, 190, 205, 215, 222, 225, 225, 225, 225, 225, 225, 225][f]
    c.rect(15, 14, 1, 18, 'o')
    cols = ['R', 'B', 'G', 'Y']
    for k in range(4):
        a = math.radians(turn + 90 * k)
        b = math.radians(turn + 90 * k + 90)
        p0 = (cx, cy)
        p1 = (round(cx + 12 * math.cos(a)), round(cy + 12 * math.sin(a)))
        p2 = (round(cx + 7 * math.cos(b - math.radians(45)) * 1.0), round(cy + 7 * math.sin(b - math.radians(45))))
        s2.tri(c, [p0, p1, p2], cols[k])
    if f >= 9:
        for k in range(4):
            if f >= 9 + k:
                a = math.radians(turn + 90 * k + 22)
                x, y = round(cx + 6.5 * math.cos(a)), round(cy + 6.5 * math.sin(a))
                letter(c, WINDS[k], x, y - 2, 'W')
    c.rect(14, 12, 3, 3, 'Y')
    c.px(15, 13, 'o')


XI2 = ['...#...', '#######', '...#...', '.#####.', '.......', '.#####.', '.#...#.', '.#####.', '#######',
       '.#...#.', '.......', '.#####.', '.#...#.', '.#####.']


def paper_cut(c, f, halves):
    """Red diamond paper-cut; the 喜 characters light row by row, then a wind tile turns over in each corner.
    halves: x offsets of each 7-wide 喜 (two for 囍, one for a single 喜). The design is centred on column 15."""
    for y in range(32):
        for x in range(31):
            d = abs(x - 15) + abs(y - 15)
            if d <= 15:
                c.px(x, y, 'r' if d == 15 else 'R')
    rows_lit = min(f * 2 + 2, 14)
    for j in range(14):
        for half in halves:
            for i, b in enumerate(XI2[j]):
                if b == '#':
                    c.px(half + i, 9 + j, 'y' if j < rows_lit else 'r')
    corners = [(0, 0), (26, 0), (26, 25), (0, 25)]
    for i, (x, y) in enumerate(corners):
        small(c, x, y, WINDS[i], edge='Y' if f >= 8 + 2 * i else 'K', up=f >= 8 + 2 * i)


def gw4_shuangxi(c, f):  # APPROVED for Great Winds: a red paper-cut 囍 (double joy)
    paper_cut(c, f, (8, 16))


def sw_xi(c, f):  # APPROVED layout for Small Four Winds: the same paper-cut with a single 喜
    paper_cut(c, f, (12,))


def gw5_kite(c, f):  # a kite marked 大 flies; its tail is four wind tiles that light one by one
    bob = [0, 0, -1, -1, 0, 0, 1, 1][f % 8]
    kx, ky = 9, 9 + bob
    for y in range(-8, 9):
        w = 8 - abs(y)
        for x in range(-w, w + 1):
            c.px(kx + x, ky + y, 'R' if (x < 0) == (y < 0) else 'Y')
    glyph(c, DA, kx - 4, ky - 4, 'K')
    pts = []
    for t in range(4):
        x = 11 + t * 5
        y = 18 + t * 2 + round(math.sin((f + t * 2) * math.pi / 4))
        pts.append((x, y))
    c.line(kx, ky + 8, pts[0][0] + 2, pts[0][1], 'S')
    for a, b in zip(pts, pts[1:]):
        c.line(a[0] + 2, a[1], b[0] + 2, b[1], 'S')
    for t, (x, y) in enumerate(pts):
        small(c, x, y, WINDS[t], edge='Y' if f >= 3 + t * 3 else 'K', up=f >= 3 + t * 3)


def gw6_compass(c, f):  # a compass: the needle swings to East, South, West, North; each wind lights as it lands
    c.disc(15, 15, 15, 'K')
    c.disc(15, 15, 14, 'v')
    c.ring(15, 15, 11, 'w')
    seats = {'E': (26, 13), 'S': (15, 24), 'W': (4, 13), 'N': (15, 2)}
    angles = {'E': 0, 'S': 90, 'W': 180, 'N': 270}
    stops = [3, 6, 9, 12]
    path = [-30, -10, 0, 0, 40, 80, 90, 90, 140, 175, 180, 180, 230, 262, 270, 270]
    ang = math.radians(path[f])
    for i, code in enumerate(WINDS):
        x, y = seats[code]
        letter(c, code, x, y, 'R' if f >= stops[i] - 1 else 's')
    tip = (15 + 9 * math.cos(ang), 15 + 9 * math.sin(ang))
    tail = (15 - 6 * math.cos(ang), 15 - 6 * math.sin(ang))
    side = (math.cos(ang + math.pi / 2) * 2, math.sin(ang + math.pi / 2) * 2)
    s2.tri(c, [(round(tip[0]), round(tip[1])), (round(15 + side[0]), round(15 + side[1])),
               (round(15 - side[0]), round(15 - side[1]))], 'R')
    s2.tri(c, [(round(tail[0]), round(tail[1])), (round(15 + side[0]), round(15 + side[1])),
               (round(15 - side[0]), round(15 - side[1]))], 'S')
    c.px(15, 15, 'Y')
    if f >= 12:
        c.sparkle(28, 28, [1, 2][f % 2])
        c.sparkle(3, 28, [2, 1][f % 2])


def lantern(c, x, y, code, lit):
    body = 'R' if lit else 'r'
    c.rect(x + 2, y, 3, 1, 'Y' if lit else 'o')
    for j, wd in enumerate([5, 7, 7, 7, 7, 7, 7, 5]):
        c.rect(x + (7 - wd) // 2, y + 1 + j, wd, 1, body)
    c.rect(x + 1, y + 2, 1, 6, 'O' if lit else 'r')
    c.rect(x + 2, y + 9, 3, 1, 'Y' if lit else 'o')
    c.rect(x + 3, y + 10, 1, 3, 'Y' if lit else 'o')
    letter(c, code, x + 3, y + 2, 'y' if lit else 't')


def gw7_lanterns(c, f):  # four red lanterns sway on a line; each lights and shows its wind
    c.rect(0, 1, 31, 1, 'o')
    for i in range(4):
        sway = [0, 1, 0, -1][(f // 2 + i) % 4] if f >= 12 else 0
        x, y = i * 8, 6 + (i % 2) * 6
        c.rect(x + 3, 2, 1, y - 2, 's')
        lantern(c, x + sway, y, WINDS[i], f >= 1 + 3 * i)


def gw8_firecrackers(c, f):  # a string of firecrackers pops from the bottom up; each pop leaves a wind tile
    c.rect(15, 0, 1, 32, 'o')
    spots = [(17, 21), (7, 14), (17, 7), (7, 0)]
    for i, (x, y) in enumerate(spots):
        pop = 1 + 3 * i
        if f < pop:
            c.rect(x, y + 3, 7, 4, 'R')
            c.rect(x, y + 3, 7, 1, 'O')
            c.rect(x, y + 3, 1, 4, 'Y')
            c.rect(x + 6, y + 3, 1, 4, 'Y')
        elif f < pop + 2:
            c.sparkle(x + 3, y + 5, 4 if f == pop else 2, 'O' if f == pop else 'y')
        else:
            tile(c, x, y, 7, 10, WINDS[i], edge='Y' if f >= 13 and f % 2 else 'K')


def gw9_bunting(c, f):  # festival bunting flutters; each pennant shows a wind; the name lights below
    cols = ['R', 'Y', 'B', 'G']
    for x in range(32):
        c.px(x, 1 + round(1.5 * math.sin(x / 31 * math.pi)), 'o')
    for i in range(4):
        x0 = 1 + i * 8
        top = 2 + round(1.5 * math.sin((x0 + 3) / 31 * math.pi))
        tip = [0, 1, 0, -1][(f + i) % 4]
        up = f >= i * 2
        if not up:
            continue
        s2.tri(c, [(x0, top), (x0 + 6, top), (x0 + 3 + tip, top + 11)], cols[i])
        letter(c, WINDS[i], x0 + 3, top + 1, 'W' if cols[i] in 'RBG' else 'K')
    lit = [f >= 9, f >= 11, f >= 13]
    for i, g in enumerate([DA, SI, XI]):
        glyph(c, g, 1 + i * 10, 21, 'Y' if lit[i] else 's')


def gw10_day(c, f):  # the sun rises over East, crosses South and sets in West; the moon comes up over North
    xs = [2, 9, 16, 23]
    on = min(f // 3, 3) if f < 12 else 4
    for i, x in enumerate(xs):
        lit = i < on or (i == on)
        tile(c, x, 19, 7, 10, WINDS[i], edge='Y' if (i == on or on == 4) else 'K')
        del lit
    c.rect(1, 29, 30, 2, 'o')
    t = min(f, 11) / 11
    if f < 9:
        a = math.pi * (1 - min(f, 8) / 8 * 2 / 3)
        sx, sy = 15 + 13 * math.cos(a), 15 - 11 * math.sin(a)
        c.disc(round(sx), round(sy), 3, 'Y')
        c.disc(round(sx), round(sy), 2, 'y')
    else:
        mx, my = 26, [14, 10, 7, 6, 6, 6, 6][min(f - 9, 6)]
        c.disc(mx, my, 3, 'v')
        c.disc(mx + 2, my - 1, 2.5, None)
        for (px, py) in list(c.p):
            pass
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                if (dx - 2) ** 2 + (dy + 1) ** 2 <= 5 and (mx + dx, my + dy) in c.p and c.p[(mx + dx, my + dy)] == 'v':
                    del c.p[(mx + dx, my + dy)]
    del t
    if f >= 12:
        c.sparkle(6, 6, [1, 2][f % 2])


# ======================= SMALL FOUR WINDS 小四喜 =======================
def sw1_chimes(c, f):  # wind chimes: three long rods and one short; a striker rings each in turn
    c.rect(3, 2, 25, 2, 'o')
    lens = [17, 15, 13, 8]
    for i in range(4):
        x = 4 + i * 6
        hit = f >= 1 + 3 * i and f < 4 + 3 * i
        swing = 1 if hit and (f - 1 - 3 * i) == 0 else 0
        lit = f >= 1 + 3 * i
        c.rect(x + 2, 4, 1, 2, 's')
        c.rect(x + swing, 6, 5, lens[i], 'y' if hit else ('Y' if lit and f >= 12 and f % 2 == 0 else 'S'))
        c.rect(x + swing, 6, 1, lens[i], 'W' if not hit else 'Y')
        letter(c, WINDS[i], x + 2 + swing, 6 + lens[i] - 6, 'K')
        if hit:
            rise = f - 1 - 3 * i
            c.px(x + 6, 8 - rise * 2, 'C')
            c.px(x + 7, 7 - rise * 2, 'C')


def sw2_fan(c, f):  # a folding fan opens rib by rib; 小四喜 lights on the paper
    px, py = 15, 28
    half = min(f, 7) / 7 * 90
    for ang in range(0, 181):
        if abs(ang - 90) > half:
            continue
        a = math.radians(ang)
        panel = int(ang // 20) % 2
        for r in range(4, 16):
            x, y = round(px + r * math.cos(a)), round(py - r * math.sin(a))
            c.px(x, y, 'R' if panel else 'r')
    for k in range(10):
        ang = k * 20
        if abs(ang - 90) <= half:
            a = math.radians(ang)
            c.line(px, py, round(px + 15 * math.cos(a)), round(py - 15 * math.sin(a)), 'o')
    c.rect(14, 27, 3, 4, 't')
    if f >= 8:
        for i, (g, (gx, gy)) in enumerate(zip([XIAO, SI, XI], [(2, 18), (11, 13), (20, 18)])):
            glyph(c, g, gx, gy, 'y' if f >= 8 + i * 2 else 'r')


def sw3_red_packet(c, f):  # a red packet opens; three wind tiles rise out, the fourth only half way
    rise = [0, 0, 0, 0, 0, 3, 6, 9, 12, 14, 14, 14, 14, 14, 14, 14][f]
    wig = [0, 1, 0, -1][f % 4] if f < 4 else 0
    if f >= 4:  # the open flap stands up behind the tiles
        s2.tri(c, [(1, 15), (30, 15), (15, 9)], 'r')
        s2.tri(c, [(1, 15), (30, 15), (16, 9)], 'r')
    for i in range(4):
        r = rise if i < 3 else min(rise, 7)
        tile(c, 2 + i * 7, 14 - r, 7, 10, WINDS[i], edge='Y' if f >= 11 and f % 2 == 0 else 'K')
    c.box(1 + wig, 15, 30, 16, 'R', edge='r')
    c.disc(15.5 + wig, 22, 3.5, 'Y')
    c.disc(15.5 + wig, 22, 1.6, 'R')
    if f < 4:
        s2.tri(c, [(1 + wig, 15), (30 + wig, 15), (15 + wig, 21)], 'r')
        s2.tri(c, [(1 + wig, 15), (30 + wig, 15), (16 + wig, 21)], 'r')


def cloud(c, cx, cy, s, code, lit):
    if s <= 0:
        return
    s *= 1.5
    for dx, dy, r in ((-3, 1, 3), (0, -1, 4), (3, 1, 3)):
        c.disc(cx + round(dx * s), cy + round(dy * s), r * s, 'S')
    for dx, dy, r in ((-3, 1, 3), (0, -1, 4), (3, 1, 3)):
        c.disc(cx + round(dx * s), cy + round(dy * s), r * s - 1, 'W')
    if s >= 1.1:
        letter(c, code, cx, cy - 2, 'Y' if lit else 'K')


def sw4_clouds(c, f):  # four little clouds puff in, one per wind; the North cloud is smaller
    pos = [(8, 8), (23, 8), (8, 23), (23, 24)]
    for i, (x, y) in enumerate(pos):
        if f < 3 * i:
            continue
        grow = min((f - 3 * i + 1) / 3, 1)
        full = 1.0 if i < 3 else 0.75
        drift = [0, 1][(f // 4 + i) % 2] if f >= 12 else 0
        cloud(c, x + drift, y, grow * full, WINDS[i], f >= 12)


def sw5_flapboard(c, f):  # an airport flap board flips through letters and lands on E, S, W, N
    c.box(3, 2, 26, 29, 'n', edge='K')
    spots = [(5, 4), (17, 4), (5, 17), (17, 17)]
    cycle = 'NSEWSWEN'
    for i, (x, y) in enumerate(spots):
        land = 3 + 3 * i
        code = WINDS[i] if f >= land else cycle[(f + i * 3) % 8]
        c.rect(x, y, 10, 12, 'N')
        face(c, code, x + (10 - face_w(code, 2)) // 2, y + 1, 2, 'y' if f >= land else 'W')
        c.rect(x, y + 6, 10, 1, 'n')
        n = 3 if i < 3 else 2
        for p in range(n):
            c.px(x + 5 - n + p * 2 + (0 if n == 3 else 1), y + 12, 'Y' if f >= land else 's')


def sw6_seal(c, f):  # a red seal stamps 小, then 四, then 喜 onto paper
    c.rect(0, 9, 31, 13, 'v')
    pressed = sum(1 for i in range(3) if f >= 2 + 4 * i)
    for i in range(pressed):
        x = i * 10
        c.rect(x, 10, 11, 11, 'R')
        glyph(c, [XIAO, SI, XI][i], x + 1, 11, 'v')
    i = min(f // 4, 2)
    if f < 12:
        ph = f % 4
        lift = [6, 1, 0, 4][ph] if f < 12 else 9
        x = i * 10
        y = 10 - lift - 6
        c.rect(x + 1, y, 9, 6, 't')
        c.rect(x + 3, y - 3, 5, 3, 'o')
        c.rect(x + 4, y - 4, 3, 1, 'o')
    else:
        c.sparkle(29, 6, [1, 2][f % 2])
        c.sparkle(2, 25, [2, 1][f % 2])


def sw7_bubbles(c, f):  # wind bubbles rise and pop at the top; the North bubble is small
    for i in range(4):
        start = i * 4
        t = (f - start) % 16
        y = 34 - t * 3
        x = [7, 23, 9, 22][i]
        r = 5 if i < 3 else 3.5
        if t <= 9:
            c.ring(x, y, r, 'C')
            c.px(x - 2, y - 3, 'W')
            letter(c, WINDS[i], x, y - 2, 'W' if i < 3 else 'C')
        elif t <= 10:
            c.sparkle(x, y + 2, 2, 'C')


def sw8_windsock(c, f):  # a windsock fills stripe by stripe; the last (North) stripe only half fills
    c.rect(2, 3, 2, 29, 'S')
    c.rect(1, 30, 4, 2, 's')
    full = sum(1 for i in range(4) if f >= 2 + 3 * i)
    x, top, bot = 4, 4, 14
    for i in range(4):
        w = 7 if i < 3 else 5
        if i < full and (i < 3 or True):
            droop = 0 if i < 3 else 3
            for dx in range(w):
                shrink = (i * 7 + dx) // 7
                t = top + shrink + (droop * dx // w if i == 3 else 0)
                b = bot - shrink + (droop * dx // w if i == 3 else 0)
                c.rect(x + dx, t, 1, b - t + 1, 'R' if i % 2 == 0 else 'W')
            c.rect(x, top + i, 1, bot - top - 2 * i + 1, 'K')
            letter(c, WINDS[i], x + w // 2, 7 + (1 if i == 3 else 0), 'W' if i % 2 == 0 else 'R')
        else:
            for k in range(4 - i):
                c.rect(x + k * 2, top + i + 2 + k * 3, 3, 3, 'r' if (i + k) % 2 == 0 else 'w')
            break
        x += w
    for k in range(3):
        gx = (f * 4 + k * 13) % 36 - 4
        c.rect(gx, 19 + k * 4, 6, 1, 'S')


def sw9_bowls(c, f):  # tiles drop into four bowls: three each for E, S, W, two for N
    order = [(b, t) for b, n in enumerate([3, 3, 3, 2]) for t in range(n)]
    xs = [0, 8, 16, 24]
    for j, (b, t) in enumerate(order):
        if f < j:
            continue
        fall = [9, 4, 0][min(f - j, 2)]
        c.rect(xs[b] + 1, 19 - t * 3 - fall, 5, 3, 'K')
        c.rect(xs[b] + 2, 19 - t * 3 - fall, 3, 2, 'W')
    for i, x in enumerate(xs):
        done = f >= sum([3, 3, 3, 2][:i + 1])
        c.rect(x, 22, 7, 1, 'o')
        for j, wd in enumerate([7, 7, 7, 5, 5, 3]):
            c.rect(x + (7 - wd) // 2, 23 + j, wd, 1, 'T')
        letter(c, WINDS[i], x + 3, 23, 'y' if done else 't')
        c.rect(x + 2, 29, 3, 1, 't')
    if f >= 12:
        c.sparkle(15, 6, [1, 2][f % 2])


def sw10_junk(c, f):  # a junk boat's sail catches the wind; 小四喜 lights panel by panel
    bob = [0, 0, 1, 1][f % 4]
    bulge = min(f, 4)
    c.rect(15, 1 + bob, 1, 28, 't')
    for p in range(3):
        y0 = 1 + p * 9 + bob
        for j in range(9):
            b = round(bulge * math.sin((j + 0.5) / 9 * math.pi) / 4 * 2)
            c.rect(10 - b, y0 + j, 11, 1, 'v' if j % 9 else 'v')
        c.rect(9 - bulge // 2, y0, 13 + bulge // 2, 1, 'o')
        lit = f >= 5 + p * 3
        glyph(c, [XIAO, SI, XI][p], 11 - (bulge // 2), y0 + 1 - 1 + 1 if False else y0, 'R' if lit else 'w')
    c.rect(4, 27 + bob, 23, 2, 'o')
    c.rect(6, 29 + bob, 19, 1, 't')
    for x in range(0, 32, 2):
        c.px(x + (f % 2), 31, 'B')


# ======================= ALL HONORS 字一色 =======================
def char_pixels(rows):
    """Pixels of a 9x9 character in stroke-ish order (row by row, but each row left to right)."""
    return [(i, j) for j, r in enumerate(rows) for i, b in enumerate(r) if b == '#']


def ah1_brush(c, f):  # a brush writes 字一色 stroke by stroke; a red seal goes on at the end
    c.rect(0, 7, 31, 17, 'v')
    chars = [ZI, YI, SE]
    total = [len(char_pixels(g)) for g in chars]
    budget = min(f, 11) / 11
    order = []
    for k, g in enumerate(chars):
        order += [(k, p) for p in char_pixels(g)]
    n = round(len(order) * budget)
    tip = None
    for k, (i, j) in order[:n]:
        c.px(1 + k * 10 + i, 11 + j, 'K')
        tip = (1 + k * 10 + i, 11 + j)
    if f < 12 and tip:
        x, y = tip
        c.line(x + 1, y - 1, x + 5, y - 6, 'o')
        c.px(x + 1, y - 1, 'K')
        c.px(x + 2, y - 2, 'D')
    if f >= 12:
        c.rect(26, 21, 4, 4, 'R')
        c.px(27, 22, 'v')
    del total


def ah2_scroll(c, f):  # APPROVED (+ brush, Bryan 2026-11-27): a hanging scroll unrolls, then a brush writes 字一色 down it
    drop = min(f * 6, 28)
    c.rect(7, 1, 17, 2, 'o')
    c.px(6, 1, 't')
    c.px(24, 1, 't')
    c.rect(9, 3, 13, drop, 'v')
    c.rect(8, 3 + drop, 15, 2, 'o')
    c.px(7, 3 + drop, 't')
    c.px(23, 3 + drop, 't')
    order = [(11 + i, 3 + k * 9 + j) for k, g in enumerate([ZI, YI, SE]) for j, r in enumerate(g) for i, ch in enumerate(r)
             if ch == '#']
    n = round(len(order) * min(max(f - 5, 0) / 8, 1))
    for (x, y) in order[:n]:
        c.px(x, y, 'K')
    if 5 <= f < 14 and n:
        x, y = order[n - 1]
        c.line(x + 1, y - 1, x + 6, y - 6, 'o')
        c.px(x + 1, y - 1, 'K')
        c.px(x + 2, y - 2, 'D')
    if f >= 14:
        c.rect(20, 27, 2, 2, 'R')
        c.sparkle(3, 6, [1, 2][f % 2])
        c.sparkle(27, 24, [2, 1][f % 2])


NUM_FACE = {
    '3p': lambda c, x, y: [c.px(x + 1 + d, y + 1 + d * 2, 'B') for d in range(3)],
    '5s': lambda c, x, y: (c.rect(x + 1, y + 1, 1, 6, 'G'), c.rect(x + 4, y + 1, 1, 6, 'G'), c.rect(x + 2, y + 3, 2, 2, 'R')),
    '7m': lambda c, x, y: (c.rect(x + 1, y + 1, 4, 1, 'K'), c.rect(x + 2, y + 2, 1, 2, 'K'), c.rect(x + 1, y + 5, 4, 2, 'R')),
}


def ah3_no_numbers(c, f):  # number tiles drop out of the hand; honour tiles drop in to replace them
    start = ['E', '3p', 'Z', '5s', 'N', 'F', '7m']
    final = ['E', 'S', 'Z', 'W', 'N', 'F', 'B']
    pos = [(2, 3), (9, 3), (16, 3), (23, 3), (5, 17), (12, 17), (19, 17)]
    swaps = [1, 3, 6]
    for i, ((x, y), code) in enumerate(zip(pos, start)):
        if i in swaps:
            k = swaps.index(i)
            t0 = 1 + k * 4
            if f < t0:
                c.box(x, y, 7, 10, 'W')
                NUM_FACE[code](c, x, y)
            elif f < t0 + 2:
                dy = (f - t0 + 1) * 7
                c.box(x, y + dy, 7, 10, 'w', edge='s')
            else:
                dy = [8, 3, 0][min(f - t0 - 2, 2)]
                tile(c, x, y - dy, 7, 10, final[i], edge='Y' if f - t0 - 2 <= 2 else 'K')
        else:
            tile(c, x, y, 7, 10, code, edge='Y' if f >= 14 else 'K')


def ah4_neon(c, f):  # a neon sign flickers on character by character
    c.box(0, 6, 31, 21, 'n', edge='N')
    on = [f in (1, 3) or f >= 4, f in (5, 7) or f >= 8, f in (9, 10) or f >= 11]
    for k, g in enumerate([ZI, YI, SE]):
        x0, y0 = 1 + k * 10, 12
        pts = [(x0 + i, y0 + j) for j, r in enumerate(g) for i, b in enumerate(r) if b == '#']
        if on[k]:
            for (x, y) in pts:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in pts:
                        c.px(q[0], q[1], 'P')
        for (x, y) in pts:
            c.px(x, y, 'W' if on[k] else 'D')
    c.rect(4, 3, 1, 3, 's')
    c.rect(26, 3, 1, 3, 's')


def ah5_lens(c, f):  # a magnifying glass slides along the honour tiles, enlarging each in turn
    codes = ['E', 'S', 'W', 'N', 'Z', 'F', 'B']
    for i, code in enumerate(codes):
        x = 1 + i * 4
        c.rect(x, 22, 5, 8, 'K')
        c.rect(x + 1, 23, 3, 6, 'W')
        face(c, code, x + 1, 23)
    under = min(f * 7 // 13, 6)
    lx = 3 + under * 4
    cx, cy = min(max(lx, 9), 21), 11
    c.disc(cx, cy, 7, 'W')
    c.ring(cx, cy, 7, 'S')
    c.ring(cx, cy, 8, 'K')
    letter(c, codes[under], cx, cy - 5, None, 2)
    c.line(cx + 6, cy + 6, cx + 9, cy + 9, 'o')
    c.line(cx + 7, cy + 6, cx + 10, cy + 9, 'o')
    if f >= 14:
        c.sparkle(4, 4, 2)


def ah6_reels(c, f):  # a slot machine's three reels stop one by one on honour tiles
    c.box(0, 4, 31, 24, 'r')
    land = ['E', 'Z', 'B']
    spin = ['S', 'F', 'E', 'B', 'Z', 'S', 'F']
    for i in range(3):
        x = 2 + i * 10
        stop = 4 + 3 * i
        c.rect(x, 8, 9, 16, 'K')
        c.rect(x + 1, 9, 7, 14, 'W')
        if f >= stop:
            letter(c, land[i], x + 4, 11, None, 2)
        else:
            off = (f * 5 + i * 3) % 14
            for k, code in enumerate((spin[(f + i) % 7], spin[(f + i + 1) % 7])):
                y = 9 - off + k * 14 + 2
                tmp = sp.C()
                letter(tmp, code, x + 4, y, None, 2)
                for (px, py), col in tmp.p.items():
                    if 9 <= py < 23:
                        c.px(px, py, col)
        if f >= 13 and f % 2 == 0:
            c.rect(x, 8, 9, 1, 'Y')
            c.rect(x, 23, 9, 1, 'Y')
    for k in range(8):
        c.px(2 + k * 4, 5, 'y' if (k + f) % 2 else 'O')
        c.px(2 + k * 4, 26, 'O' if (k + f) % 2 else 'y')


def ah7_book(c, f):  # a book turns its pages: winds, then dragons, then the name
    spreads = [('E', 'S'), ('W', 'N'), ('Z', 'F'), ('B', None)]
    s = min(f // 4, 3)
    c.rect(0, 26, 31, 2, 'r')
    c.rect(0, 8, 15, 19, 'W')
    c.rect(16, 8, 15, 19, 'W')
    c.rect(15, 8, 1, 19, 'w')
    c.rect(0, 8, 15, 1, 'w')
    c.rect(16, 8, 15, 1, 'w')
    l, r = spreads[s]
    letter(c, l, 7, 12, None, 2)
    if r:
        letter(c, r, 23, 12, None, 2)
    else:
        for k, g in enumerate([ZI, YI, SE]):
            pass
        glyph(c, ZI, 19, 9, 'R')
        glyph(c, YI, 19, 13, 'R') if False else None
        glyph(c, SE, 19, 17, 'R') if False else None
        c.sparkle(23, 4, [1, 2][f % 2])
    ph = f % 4
    if ph in (2, 3) and s < 3:
        w = [0, 0, 10, 4][ph]
        x = 16 if ph == 2 else 15 - w
        c.rect(x, 6, w, 19, 'v')
        c.rect(x, 6, w, 1, 'w')


def ah8_well(c, f):  # honour tiles fall into a well and stack up, the last row completes and flashes
    c.rect(1, 6, 1, 25, 'S')
    c.rect(30, 6, 1, 25, 'S')
    c.rect(1, 30, 30, 1, 'S')
    codes = ['E', 'S', 'W', 'N', 'Z', 'F', 'B']
    slots = [(5 + i * 5 + (i > 1) * 1, 23) for i in range(4)] + [(8 + i * 5, 16) for i in range(3)]
    slots = [(2 + i * 7, 20) for i in range(4)] + [(5 + i * 7, 10) for i in range(3)]
    for k, ((x, y), code) in enumerate(zip(slots, codes)):
        t0 = k * 2
        if f < t0:
            break
        yy = [y - 14, y - 6][f - t0] if f - t0 < 2 else y
        tile(c, x, yy, 7, 10, code, edge='Y' if f >= 14 and f % 2 == 0 else 'K')
    del slots


def ah9_curtain(c, f):  # stage curtains open; a spotlight lights 字一色 one character at a time
    open_ = min(f, 7) / 7
    for k, g in enumerate([ZI, YI, SE]):
        lit = f >= 8 + k * 2
        glyph(c, g, 1 + k * 10, 13, 'y' if lit else 'o')
    w = round(15 * (1 - open_)) + 2
    for side in (0, 1):
        x0 = 0 if side == 0 else 31 - w
        c.rect(x0, 4, w, 28, 'R')
        for fx in range(x0 + 1, x0 + w, 3):
            c.rect(fx, 4, 1, 28, 'r')
    c.rect(0, 0, 31, 4, 'r')
    for x in range(0, 31, 2):
        c.px(x, 4, 'Y')
    c.rect(0, 30, 31, 2, 'o')


def ah10_decode(c, f):  # random static clears and the name 字一色 comes through
    c.box(0, 7, 31, 18, 'n', edge='N')
    rnd = random.Random(f * 7 + 1)
    p = min(f / 10, 1)
    pts = set()
    for k, g in enumerate([ZI, YI, SE]):
        for j, r in enumerate(g):
            for i, b in enumerate(r):
                if b == '#':
                    pts.add((1 + k * 10 + i, 11 + j))
    for x in range(1, 30):
        for y in range(8, 24):
            r = rnd.random()
            if (x, y) in pts:
                if r < p:
                    c.px(x, y, 'Y' if f >= 11 else 'W')
                elif r < p + (1 - p) * 0.5:
                    c.px(x, y, 'S')
            elif r < (1 - p) * 0.45:
                c.px(x, y, rnd.choice('Sswv'))
    if f >= 12:
        c.sparkle(29, 5, [1, 2][f % 2])


GREAT = [gw1_table, gw2_gusts, gw3_pinwheel, gw4_shuangxi, gw5_kite, gw6_compass, gw7_lanterns, gw8_firecrackers,
         gw9_bunting, gw10_day]
SMALL4 = [sw1_chimes, sw2_fan, sw3_red_packet, sw4_clouds, sw5_flapboard, sw6_seal, sw7_bubbles, sw8_windsock,
          sw9_bowls, sw10_junk]
HONORS = [ah1_brush, ah2_scroll, ah3_no_numbers, ah4_neon, ah5_lens, ah6_reels, ah7_book, ah8_well, ah9_curtain,
          ah10_decode]

FINAL_GROUP1 = [gw4_shuangxi, sw_xi, ah2_scroll]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(GREAT, 16, f'{out}/greatwinds.png')
    s2.sheet(SMALL4, 16, f'{out}/smallwinds.png')
    s2.sheet(HONORS, 16, f'{out}/allhonors.png')
    s2.sheet(FINAL_GROUP1, 16, f'{out}/group1_final.png')
