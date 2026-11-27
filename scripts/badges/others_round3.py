"""8 more options each for the 6 hands still undecided (Bryan, 2026-11-27):
Heavenly Hand, Four Concealed Pungs, Mixed Suit, All Simples, Ping Hu, Zi Mo.
Every idea here is new: none repeats an earlier option.
Run:  python3 -I tools/others_round3.py <out_dir>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import t, glyph, digit, water, ground, glint, lerp, arc, clamp01, tri, htile  # noqa: E402
from legendary4 import TIAN, cloud  # noqa: E402

X3 = [5, 12, 19]
X4 = [2, 9, 16, 23]
SI = ['#########', '#..#.#..#', '#..#.#..#', '#..#.#..#', '#.#...###', '##......#', '#.......#', '#########', '.........']


# ======================= HEAVENLY HAND 天糊 =======================
def hv1_sunbeam_slide(c, f):  # a tile slides down a sunbeam from a cloud and lands in the dealer's hand
    for k in range(12):
        c.line(5 + k, 6 + k, 22 + k // 3, 26, 'v' if k % 2 else 'y')
    cloud(c, 7, 5, 4)
    u = clamp01(f / 9)
    x, y = lerp(6, 21, u), lerp(6, 18, u)
    htile(c, round(x), round(y), 7, 10, 'E', edge='Y' if f >= 10 and f % 2 else 'K')
    c.rect(18, 28, 12, 2, 'T')
    if f >= 10:
        glint(c, f, (28, 4))


def hv2_deal_flash(c, f):  # the deal: tiles fly from the wall into the hand, and in a flash the hand has already won
    for k in range(7):
        c.rect(1 + k * 4, 1, 4, 5, 'K'); c.rect(2 + k * 4, 2, 2, 3, 'G')
    n = min(f + 1, 8)
    for k in range(min(n, 7)):
        x = 1 + k * 4
        c.rect(x, 20, 4, 8, 'K'); c.rect(x + 1, 21, 2, 6, 'Y' if f >= 9 else 'W')
    if f < 8:
        u = (f % 1)
        c.rect(1 + (f % 7) * 4, 10, 4, 6, 'K')
    if f >= 9:
        glyph(c, TIAN, 11, 8, 'Y' if f % 2 else 'y')


def hv3_start_flag(c, f):  # the starting flag drops, and the hand wins at the start line before anyone moves
    for y in range(26, 31):
        for x in range(0, 31, 2):
            c.px(x + (y % 2), y, 'W')
    c.rect(4, 4, 1, 22, 'S')
    drop = f >= 3
    fx, fy = (5, 4) if not drop else (5, 14)
    for j in range(6):
        for i in range(8):
            if (i + j) % 2 == 0:
                c.px(fx + i + (1 if (f + j) % 4 < 2 else 0), fy + j, 'K')
            else:
                c.px(fx + i + (1 if (f + j) % 4 < 2 else 0), fy + j, 'W')
    if f >= 5:
        htile(c, 18, 14, 7, 10, 'E', edge='Y' if f % 2 else 'K')
        glint(c, f, (27, 8))


def hv4_sunburst(c, f):  # rays of light turn slowly behind the character 天
    a0 = f * math.pi / 32
    for k in range(12):
        a = a0 + k * math.pi / 6
        for r in range(9, 16):
            for w in (-1, 0, 1):
                x = 15 + r * math.cos(a) - w * math.sin(a) * r / 15
                y = 15 + r * math.sin(a) + w * math.cos(a) * r / 15
                c.px(round(x), round(y), 'y' if k % 2 else 'O')
    c.disc(15, 15, 8, 'R')
    glyph(c, TIAN, 11, 11, 'Y')


def hv5_cloud_lift(c, f):  # a tile rides a little cloud up into the sky like a lift
    y = round(lerp(22, 8, clamp01(f / 10)))
    htile(c, 12, y - 10, 7, 10, 'E', edge='Y' if f >= 10 and f % 2 else 'K')
    cloud(c, 15, y + 2, 4)
    for k in range(3):
        c.px(4 + k * 11, (y + 12 + k * 3) % 32, 'v')
    if f >= 11:
        glint(c, f, (27, 3), (4, 3))


def hv6_star_outline(c, f):  # four stars appear at the corners, then lines join them into the shape of a tile
    corners = [(9, 5), (21, 5), (21, 27), (9, 27)]
    for k, (x, y) in enumerate(corners):
        if f >= k:
            c.sparkle(x, y, 1 if f < 12 else [1, 2][(f + k) % 2], 'y')
    n = clamp01((f - 4) / 6)
    pts = corners + [corners[0]]
    total = 4 * n
    for k in range(4):
        seg = clamp01(total - k)
        if seg > 0:
            a, b = pts[k], pts[k + 1]
            c.line(a[0], a[1], round(lerp(a[0], b[0], seg)), round(lerp(a[1], b[1], seg)), 'y')
    if f >= 11:
        glyph(c, TIAN, 11, 12, 'Y')


def hv7_skywriting(c, f):  # a little plane writes 天 across the sky in white smoke
    order = [(4 + i * 2, 6 + j * 2) for j, r in enumerate(TIAN) for i, ch in enumerate(r) if ch == '#']
    n = round(len(order) * clamp01(f / 11))
    for (x, y) in order[:n]:
        c.rect(x, y, 2, 2, 'W' if f < 12 else 'v')
    if f < 12 and n:
        x, y = order[n - 1]
        c.rect(x + 2, y - 1, 5, 2, 'R'); c.rect(x + 4, y - 3, 1, 6, 'R'); c.px(x + 6, y, 'W')
    if f >= 12:
        glint(c, f, (28, 26))


def hv8_golden_rain(c, f):  # golden sparkles rain down on a tile until it turns to gold
    gold = clamp01((f - 4) / 6)
    c.rect(9, 11, 13, 18, 'K')
    c.rect(10, 12, 11, 16, 'Y' if gold >= 1 else ('y' if gold > 0.5 else 'W'))
    c.rect(10, 26, 11, 1, 'G')
    glyph(c, TIAN, 11, 15, 'R')
    rnd = random.Random(1)
    for k in range(10):
        x = rnd.randint(1, 29)
        y = (rnd.randint(0, 31) + f * 3) % 32
        c.px(x, y, 'y'); c.px(x, y - 1, 'O')


# ======================= FOUR CONCEALED PUNGS 四暗刻 =======================
def cc1_blanket(c, f):  # a blanket is pulled over the hand; four lumps show under it, one for each hidden pung
    cover = clamp01(f / 5)
    for i, x in enumerate(X4):
        t(c, x, 16, 'd', 3 + i)
    w = round(31 * cover)
    for x in range(w):
        lump = max(0, 3 - abs(((x - 2) % 7) - 3)) if x < 29 else 0
        c.rect(x, 14 - lump, 1, 14 + lump, 'P' if (x // 3) % 2 else 'R')
    if f >= 8:
        breath = (f // 2) % 2
        for i in range(4):
            c.px(X4[i] + 3, 11 - breath, 'R')


def cc2_burrow(c, f):  # four tiles dig down into the sand and leave four little mounds
    ground(c, 18, 'y', 'O')
    for i, x in enumerate(X4):
        u = clamp01((f - i * 2) / 4)
        y = round(lerp(6, 20, u))
        if u < 1:
            t(c, x, y, 'c', 2 + i)
            c.rect(x - 1, 18, 9, 14, 'y')
            c.rect(x - 1, 18, 9, 1, 'O')
        h = round(3 * u)
        c.rect(x, 18 - h, 7, h, 'y'); c.rect(x + 1, 18 - h, 5, 1, 'O') if h else None


def cc3_masks(c, f):  # four opera masks on a wall turn round one by one; behind each is a hidden tile
    for i, x in enumerate(X4):
        flip = f >= 2 + i * 3
        w = 7 if not (1 + i * 3 <= f <= 2 + i * 3) else 3
        xx = x + (7 - w) // 2
        if not flip:
            c.rect(xx, 9, w, 12, ['R', 'W', 'B', 'Y'][i])
            if w == 7:
                c.rect(x + 1, 12, 2, 1, 'K'); c.rect(x + 4, 12, 2, 1, 'K'); c.rect(x + 2, 17, 3, 1, 'K')
        else:
            t(c, x, 10, 'b', 3 + i, up=False if f < 12 else True, edge='Y' if f >= 12 and f % 2 else 'K')
    c.rect(0, 25, 31, 2, 'o')


def cc4_digit_wheels(c, f):  # a lock's four number wheels roll and stop one by one on 4-4-4-4
    c.box(1, 8, 29, 16, 'S', edge='s')
    for i in range(4):
        x = 3 + i * 7
        c.rect(x, 10, 5, 12, 'n')
        stop = 3 + i * 3
        v = 4 if f >= stop else (f * 3 + i) % 10
        off = 0 if f >= stop else (f % 2) * 2
        digit(c, v, x + 2, 13 + off, 'Y' if f >= stop else 'W')
    if f >= 13:
        glint(c, f, (28, 4))


def cc5_shush(c, f):  # a finger to the lips: "shh". The hand of tiles stays a secret
    c.disc(11, 15, 9, 'T')
    c.rect(7, 12, 2, 2, 'K'); c.rect(13, 12, 2, 2, 'K')
    c.rect(8, 19, 6, 1, 'r')
    up = min(f, 4)
    c.rect(10, 26 - up * 2, 2, 8 + up * 2, 'T'); c.rect(10, 26 - up * 2, 2, 1, 'v')
    for i in range(3):
        if f >= 6 + i * 2:
            c.rect(22 + i * 3, 6 + i * 3, 2, 1, 'C')
    t(c, 22, 18, 'd', 5, up=False)


def cc6_flashlight(c, f):  # a torch beam searches the dark; it lights up one hidden pung at a time
    c.rect(0, 0, 31, 32, 'n')
    k = min(f // 3, 3)
    tx = X4[k] + 3
    for r in range(3, 20):
        w = r // 3
        for d in range(-w, w + 1):
            x = round(lerp(2, tx, r / 19)) + d
            y = round(lerp(29, 19, r / 19))
            c.px(x, y, 'y' if (r + d) % 3 else 'v')
    for i, x in enumerate(X4):
        if i == k or f >= 12:
            for b in (2, 1):
                c.rect(x, 8 - 2 * b, 7, 10, 'K'); c.rect(x + 1, 9 - 2 * b, 5, 1, 'v')
            t(c, x, 8, 'c', 6, edge='Y' if f >= 12 and f % 2 else 'K')
    c.rect(0, 26, 4, 3, 'S')


def cc7_into_wall(c, f):  # four tiles are pushed into a brick wall and become bricks; the pungs are hidden
    for y in range(4, 29, 4):
        for x in range(0 if (y // 4) % 2 else -3, 31, 6):
            c.rect(x, y, 6, 4, 'o'); c.rect(x, y, 6, 1, 't'); c.rect(x, y, 1, 4, 't')
    for i, x in enumerate(X4):
        push = clamp01((f - i * 3) / 3)
        if push < 1:
            t(c, x, 12, 'b', 4 + i)
        else:
            c.rect(x, 12, 7, 10, 'T'); c.rect(x, 12, 7, 1, 't')
    if f >= 13:
        glyph(c, SI, 11, 1, 'y')


def cc8_folding_screen(c, f):  # a painted folding screen opens out panel by panel and hides the four pungs behind it
    for i, x in enumerate(X4):
        t(c, x, 14, 'd', 7)
    n = min(f // 3 + 1, 4)
    for i in range(n):
        x = 1 + i * 7
        c.rect(x, 6, 7, 22, 'R'); c.rect(x, 6, 7, 1, 'Y'); c.rect(x, 27, 7, 1, 'Y'); c.rect(x, 6, 1, 22, 'Y')
        c.disc(x + 3, 14, 1.6, ['P', 'y', 'W', 'L'][i])
        c.line(x + 1, 22, x + 5, 18, 'G')
    if f >= 12:
        c.rect(29, 6, 1, 22, 'Y')
        glint(c, f, (27, 3))


# ======================= MIXED SUIT 混一色 =======================
def mx1_soft_serve(c, f):  # a soft-serve swirl twists out in two colours, blue and red
    tri(c, [(10, 20), (20, 20), (15, 31)], 'T')
    n = min(f + 1, 12)
    for k in range(n):
        y = 19 - k * 1.3
        w = 6 - k * 0.4
        col = 'B' if (k // 2) % 2 else 'R'
        c.rect(round(15 - w), round(y), round(2 * w) + 1, 2, col)
    if f >= 12:
        c.px(15, 3, 'W')


def mx2_candy_cane(c, f):  # a candy cane's stripes, blue and red, twist round and round
    for y in range(6, 30):
        for x in range(13, 18):
            c.px(x, y, 'B' if (y + x - f) % 6 < 3 else 'R')
    for k in range(10):
        a = math.pi + k * math.pi / 9
        x, y = 10 + 5 * math.cos(a) + 5, 6 + 5 * math.sin(a)
        c.rect(round(x) - 2, round(y), 5, 2, 'B' if (k + f) % 3 else 'R')
    c.rect(13, 6, 1, 24, 'W')


def mx3_coin_two_faces(c, f):  # a coin spins: one face is a blue dot tile, the other a red dragon
    w = [13, 9, 3, 9][f % 4]
    side = (f // 2) % 2
    c.rect(15 - w // 2, 8, w, 16, 'Y'); c.rect(15 - w // 2, 8, w, 1, 'y')
    if w == 13:
        if side == 0:
            c.disc(15, 16, 3, 'B'); c.px(15, 16, 'W')
        else:
            htile(c, 12, 11, 7, 10, 'Z')
    c.rect(10, 28, 11, 1, 's')


def mx4_sand_art(c, f):  # sand pours into a bottle in layers, blue and red, one on top of the other
    c.rect(9, 8, 1, 22, 'W'); c.rect(21, 8, 1, 22, 'W'); c.rect(9, 29, 13, 1, 'W'); c.rect(13, 4, 5, 4, 'W')
    n = min(f + 1, 10)
    for k in range(n):
        y = 28 - k * 2
        wob = round(math.sin(k * 1.7))
        c.rect(10, y, 11, 2, 'B' if k % 2 else 'R')
        c.px(10 + 5 + wob, y, 'b' if k % 2 else 'r')
    if f < 11:
        c.rect(15, 2, 1, 26 - n * 2, 'B' if n % 2 else 'R')


def mx5_lava_lamp(c, f):  # in a lava lamp, blue and red blobs rise, meet and join
    c.rect(10, 5, 11, 22, 'n')
    c.rect(9, 27, 13, 4, 'S'); c.rect(11, 2, 9, 3, 'S')
    for k, col in enumerate(('B', 'R', 'B')):
        y = 24 - ((f * 2 + k * 9) % 20)
        x = 15 + round(2 * math.sin((f + k * 3) * 0.6))
        c.disc(x, y, 2.5, col)
    c.rect(10, 23, 11, 4, 'P')


def mx6_tracks_merge(c, f):  # two train tracks, blue and red, join into one, and a train runs onto it
    for y in range(32):
        if y < 16:
            dx = (16 - y) // 2
            c.px(9 - dx, y, 'B'); c.px(12 - dx, y, 'B')
            c.px(18 + dx, y, 'R'); c.px(21 + dx, y, 'R')
        else:
            c.px(13, y, 'P'); c.px(17, y, 'P')
            if y % 3 == 0:
                c.rect(12, y, 7, 1, 'o')
    ty = round(lerp(-4, 22, clamp01(f / 10)))
    c.rect(12, ty, 7, 6, 'B'); c.rect(12, ty - 6, 7, 6, 'R'); c.rect(13, ty + 1, 5, 2, 'C')


def mx7_slide_together(c, f):  # dot tiles slide in from the left and honour tiles from the right, and meet in one row
    u = clamp01(f / 8)
    for k in range(2):
        t(c, round(lerp(-16, 2, u)) + k * 7, 11, 'd', 3 + k * 2)
    for k, code in enumerate(('Z', 'E')):
        htile(c, round(lerp(33, 16, u)) + k * 7, 11, 7, 10, code)
    if f >= 9:
        c.rect(2, 22, 28, 1, 'Y' if f % 2 else 'O')
        glint(c, f, (15, 4))


def mx8_palette(c, f):  # a brush mixes blue and red paint together on a painter's palette
    c.disc(15, 17, 13, 'T'); c.disc(8, 21, 2.5, 'n')
    c.disc(10, 11, 3, 'B'); c.disc(20, 11, 3, 'R')
    mix = clamp01((f - 4) / 6)
    if f >= 4:
        c.disc(16, 20, 1.5 + 2 * mix, 'P')
    a = f * 0.9
    bx, by = 16 + round(3 * math.cos(a)), 20 + round(2 * math.sin(a))
    c.line(bx, by, bx + 8, by - 12, 'o'); c.rect(bx - 1, by - 1, 2, 2, 'P' if f >= 4 else 'B')


# ======================= ALL SIMPLES 断幺 =======================
def sm1_carrot(c, f):  # a knife chops both ends off a carrot, the leafy top and the tip
    c.rect(0, 24, 31, 3, 'o')
    left_off = f >= 4
    right_off = f >= 9
    for x in range(4, 27):
        h = 4 if x < 22 else 4 - (x - 22)
        if (x < 7 and left_off) or (x > 23 and right_off):
            continue
        c.rect(x, 18 - h // 2, 1, max(h, 1), 'O')
    if not left_off:
        c.line(3, 18, 0, 13, 'G'); c.line(3, 18, 1, 21, 'G')
    else:
        c.line(1, 22, 0, 19, 'G'); c.rect(3, 21, 3, 3, 'O')
    if right_off:
        c.rect(27, 22, 2, 2, 'O')
    kx = 6 if f < 6 else 24
    c.rect(kx, 6 + (f % 3) * 2, 1, 8, 'S'); c.rect(kx, 2 + (f % 3) * 2, 1, 4, 'o')
    if f >= 12:
        glint(c, f, (15, 8))


def sm2_volume_knob(c, f):  # a dial turns to its middle range and stays there, never at 1, never at 9
    c.disc(15, 17, 10, 'S'); c.disc(15, 17, 8, 's')
    for k in range(9):
        a = math.radians(135 + k * 33.75)
        c.px(round(15 + 12 * math.cos(a)), round(17 + 12 * math.sin(a)), 'D' if k in (0, 8) else 'Y')
    sweep = [0.5, 0.3, 0.6, 0.45, 0.55, 0.5, 0.5, 0.5][min(f // 2, 7)]
    a = math.radians(135 + sweep * 270)
    c.line(15, 17, round(15 + 7 * math.cos(a)), round(17 + 7 * math.sin(a)), 'W')
    if f >= 13:
        glint(c, f, (27, 4))


def sm3_tightrope(c, f):  # a tightrope walker steps out and stays balanced in the middle of the rope
    c.rect(0, 4, 2, 27, 'o'); c.rect(29, 4, 2, 27, 'o')
    sag = 2
    for x in range(31):
        c.px(x, 20 + round(sag * math.sin(x / 30 * math.pi)), 'S')
    x = round(lerp(3, 15, clamp01(f / 8)))
    lean = [0, 1, 0, -1][f % 4] if f < 12 else 0
    y = 21
    c.disc(x, y - 9, 1.5, 'T'); c.rect(x - 1, y - 7, 3, 5, 'R')
    c.line(x - 7, y - 6 + lean, x + 7, y - 6 - lean, 'o')
    c.line(x, y - 2, x - 1, y, 'b'); c.line(x, y - 2, x + 1, y, 'b')


def sm4_thermometer(c, f):  # a thermometer's red line rises, then settles in the safe middle band
    c.rect(13, 3, 5, 22, 'W'); c.disc(15, 26, 4, 'W'); c.disc(15, 26, 3, 'R')
    c.rect(19, 9, 2, 11, 'L')
    level = [20, 16, 10, 6, 9, 13, 12, 12][min(f // 2, 7)]
    c.rect(14, level, 3, 26 - level, 'R')
    for y in range(5, 25, 3):
        c.px(12, y, 's')
    if f >= 13:
        glint(c, f, (25, 5))


def sm5_uncouple(c, f):  # the engine and the guard's van uncouple and roll away; the middle carriages stay
    c.rect(0, 27, 31, 1, 'S')
    gap = round(lerp(0, 7, clamp01((f - 4) / 6)))
    c.rect(1 - gap, 19, 6, 8, 'K'); c.rect(2 - gap, 17, 2, 2, 'K')
    c.rect(25 + gap, 19, 6, 8, 'R')
    for k in range(3):
        x = 8 + k * 6
        c.rect(x, 19, 5, 8, ['B', 'G', 'O'][k]); c.rect(x + 1, 20, 3, 3, 'C')
    for k in range(5):
        c.px(3 + k * 6 + (gap if k == 4 else (-gap if k == 0 else 0)), 27, 'K')
    if f >= 12:
        glint(c, f, (15, 10))


def sm6_bookends(c, f):  # the two bookends are lifted away; only the books in the middle are left
    c.rect(0, 26, 31, 2, 'o')
    for k in range(6):
        c.rect(7 + k * 3, 12 + (k % 2) * 2, 3, 14 - (k % 2) * 2, ['R', 'B', 'G', 'P', 'Y', 'O'][k])
    lift = round(lerp(0, 22, clamp01((f - 3) / 7)))
    c.rect(1, 14 - lift, 5, 12, 'S'); c.rect(1, 24 - lift, 6, 2, 'S')
    c.rect(26, 14 - lift, 5, 12, 'S'); c.rect(25, 24 - lift, 6, 2, 'S')
    if f >= 11:
        glint(c, f, (15, 5))


def sm7_fence(c, f):  # a fence: the two end posts topple, and the middle posts stand
    ground(c, 27, 't', 'G')
    for k in range(7):
        x = 1 + k * 5
        end = k in (0, 6)
        fall = end and f >= (3 if k == 0 else 7)
        if not fall:
            c.rect(x, 13, 3, 14, 'o'); c.px(x + 1, 12, 'o')
        else:
            c.rect(x - 8 if k == 0 else x, 24, 11, 3, 'o')
    c.rect(4, 16, 23, 2, 'o'); c.rect(4, 22, 23, 2, 'o')


def sm8_slide_off(c, f):  # APPROVED: on a table of tiles, the 1 and the 9 slide off the two edges; the middle tiles stay
    c.rect(0, 22, 31, 2, 'o'); c.rect(3, 24, 2, 7, 't'); c.rect(26, 24, 2, 7, 't')
    t(c, 9, 12, 'c', 4)
    t(c, 16, 12, 'c', 6)
    # the ends: hold (f0-2), slide out to the edge (f3-5), tip and drop away (f6-9), gone after that
    for x0, n, d in ((2, 1, -1), (23, 9, 1)):
        if f <= 2:
            t(c, x0, 12, 'c', n)
        elif f <= 5:
            t(c, x0 + d * (f - 2), 12, 'c', n)
        elif f <= 9:
            k = f - 5
            x = x0 + d * (3 + k * 2)
            y = 12 + k * k * 2
            t(c, x, y, 'c', n)
    if f >= 11:
        c.rect(9, 11, 14, 1, 'Y' if f % 2 else 'y')
        glint(c, f, (15, 4))


# ======================= PING HU 平胡 =======================
def pf1_bowling(c, f):  # a bowling ball rolls dead straight down a flat lane
    c.rect(8, 0, 15, 32, 'T')
    for x in (10, 20):
        c.rect(x, 0, 1, 32, 't')
    for k, (dx, dy) in enumerate(((0, 0), (-2, -2), (2, -2), (-4, -4), (0, -4), (4, -4))):
        hit = f >= 11
        c.rect(15 + dx + (dx // 2 if hit else 0), 7 + dy + (2 if hit else 0), 1, 3, 'W')
    y = round(lerp(30, 10, clamp01(f / 10)))
    c.disc(15, y, 2.5, 'B'); c.px(14, y - 1, 'W')


def pf2_steamroller(c, f):  # a steamroller flattens the bumpy road into a smooth flat strip
    x = round(lerp(-12, 20, clamp01(f / 11)))
    for xx in range(31):
        bump = 0 if xx < x + 2 else (1 if (xx * 7) % 5 < 2 else 0)
        c.rect(xx, 26 - bump, 1, 6 + bump, 's' if xx < x + 2 else 'o')
    c.disc(x + 4, 23, 4, 'S'); c.rect(x + 4, 12, 9, 8, 'Y'); c.rect(x + 9, 8, 4, 4, 'n'); c.rect(x + 10, 22, 4, 4, 'K')


def pf3_street_lamps(c, f):  # a row of street lamps comes on in order, one, two, three, all along a flat road
    c.rect(0, 28, 31, 3, 's')
    for k in range(4):
        x = 3 + k * 8
        on = f >= 1 + k * 3
        c.rect(x, 10, 1, 18, 'S'); c.rect(x, 10, 4, 1, 'S'); c.rect(x + 3, 11, 2, 2, 'y' if on else 'D')
        if on:
            tri(c, [(x + 4, 13), (x + 1, 27), (x + 7, 27)], 'v')
            c.rect(x + 3, 11, 2, 2, 'y')


def pf4_ladder(c, f):  # a tile climbs a ladder rung by rung, steady and in order
    c.rect(9, 0, 1, 32, 'o'); c.rect(21, 0, 1, 32, 'o')
    for y in range(3, 32, 4):
        c.rect(10, y, 11, 1, 'o')
    y = 20 - min(f, 9) * 2
    t(c, 12, y, 'c', min(f // 4 + 1, 3), edge='Y' if f >= 10 and f % 2 else 'K')


def pf5_odometer(c, f):  # an odometer rolls through runs: 1 2 3, then 4 5 6, then 7 8 9
    c.box(2, 9, 27, 14, 'n', edge='S')
    run = min(f // 5, 2)
    roll = f % 5 == 0 and f > 0
    for k in range(3):
        x = 5 + k * 8
        c.rect(x, 11, 6, 10, 'W')
        digit(c, run * 3 + k + 1, x + 3, 13 + (2 if roll else 0), 'K', 1)
        if roll:
            c.rect(x, 11, 6, 2, 'w')
    if f >= 15:
        glint(c, f, (28, 4))


def pf6_xylophone(c, f):  # a mallet plays a run up the xylophone bars: low to high, note after note
    for k in range(6):
        h = 18 - k * 2
        x = 3 + k * 4
        c.rect(x, 14 + (18 - h) // 2, 3, h, ['R', 'O', 'Y', 'G', 'B', 'P'][k])
    k = min(f // 2, 5)
    hit = f % 2 == 0
    x = 4 + k * 4
    c.line(x + 6, 6, x + 1, 12 if hit else 9, 'o'); c.disc(x + 1, 12 if hit else 9, 1.5, 'W')
    if hit:
        c.px(x + 1, 4 - (f % 3), 'C'); c.px(x + 2, 3 - (f % 3), 'C')


def pf7_skater(c, f):  # an ice skater glides in a long straight line across smooth ice
    c.rect(0, 22, 31, 10, 'C'); c.rect(0, 22, 31, 1, 'W')
    x = round(lerp(-4, 22, clamp01(f / 12)))
    c.rect(1, 26, max(x - 1, 0), 1, 'W')
    c.disc(x, 9, 1.5, 'T'); c.rect(x - 1, 11, 3, 6, 'R')
    c.line(x, 16, x - 3, 21, 'b'); c.line(x, 16, x + 2, 21, 'b')
    c.line(x - 1, 12, x - 5, 13, 'R'); c.line(x + 1, 12, x + 5, 11, 'R')
    c.rect(x - 4, 21, 3, 1, 'S'); c.rect(x + 1, 21, 3, 1, 'S')


def pf8_glider(c, f):  # a glider sails low and level over flat green fields
    for k in range(4):
        c.rect(0, 22 + k * 2, 31, 2, 'G' if k % 2 else 'L')
    x = round(lerp(-12, 20, clamp01(f / 12)))
    c.rect(x, 12, 12, 1, 'W'); c.rect(x + 4, 10, 2, 5, 'W'); c.rect(x - 1, 11, 2, 2, 'W'); c.rect(x + 9, 12, 3, 1, 'S')
    c.rect(x - 4, 20, 10, 1, 'g')


# ======================= ZI MO 自摸 =======================
def zz1_sleeve(c, f):  # a hand pulls the winning tile out of its own sleeve, like a magic trick
    c.rect(0, 14, 14, 9, 'B'); c.rect(12, 13, 3, 11, 'W')
    c.rect(15, 15, 6, 7, 'T')
    out = round(lerp(0, 10, clamp01((f - 3) / 6)))
    if f >= 3:
        t(c, 8 + out, 8, 'd', 9, edge='Y' if f >= 10 and f % 2 else 'K')
        c.rect(15 + out // 2, 9, 4, 3, 'T')
    if f >= 10:
        glint(c, f, (27, 4))


def zz2_scratch_card(c, f):  # a coin scratches the silver off a card to reveal the winning tile
    c.box(3, 5, 25, 22, 'W', edge='K')
    t(c, 12, 11, 'c', 8, edge='Y' if f >= 12 and f % 2 else 'K')
    rows = min(f, 11)
    for y in range(7 + rows * 2, 25):
        c.rect(5, y, 21, 1, 'S' if y % 2 else 's')
    cy = 7 + rows * 2
    if f < 12:
        c.disc(16 + (f % 2) * 4, cy, 2.5, 'Y')
    else:
        glint(c, f, (28, 3))


def zz3_genie_lamp(c, f):  # rub the lamp: smoke curls out and turns into the winning tile
    c.rect(6, 22, 16, 4, 'Y'); c.rect(9, 19, 9, 3, 'Y'); c.rect(22, 21, 5, 2, 'Y'); c.rect(3, 23, 3, 2, 'Y'); c.rect(11, 26, 6, 2, 'O')
    rub = f < 4
    if rub:
        c.rect(10 + (f % 2) * 4, 16, 6, 3, 'T')
    else:
        n = min(f - 3, 6)
        for k in range(n):
            c.disc(25 - k // 2 + round(math.sin(k)), 19 - k * 2, 1.5, 'w')
        if f >= 10:
            t(c, 19, 2, 'd', 6, edge='Y' if f % 2 else 'K')


def zz4_pop_bubble(c, f):  # a finger pokes a floating bubble; it pops and leaves the winning tile
    if f < 8:
        y = 12 + round(math.sin(f * 0.8))
        c.ring(15, y, 9, 'C'); c.px(10, y - 5, 'W')
        t(c, 12, y - 5, 'b', 7)
        fx = round(lerp(31, 24, clamp01(f / 7)))
        c.rect(fx, y, 8, 3, 'T')
    elif f < 10:
        c.sparkle(15, 12, 4, 'C')
        t(c, 12, 7, 'b', 7)
    else:
        t(c, 12, 10, 'b', 7, edge='Y' if f % 2 else 'K')
        glint(c, f, (4, 4))


def zz5_pinata(c, f):  # you swing at a piñata yourself; it bursts and the winning tile drops out
    c.rect(15, 0, 1, 6, 'S')
    if f < 8:
        sw = [0, 1, 0, -1][f % 4]
        c.rect(10 + sw, 6, 11, 9, 'P'); c.rect(10 + sw, 8, 11, 2, 'Y'); c.rect(10 + sw, 12, 11, 2, 'C')
        c.rect(8 + sw, 9, 2, 2, 'P')
        bat = f % 4 == 3
        c.line(28, 28, 22 if bat else 26, 14 if bat else 18, 'o')
    else:
        for k in range(5):
            c.px(5 + k * 5, 8 + (f - 8) * 2 + k % 2, ['P', 'Y', 'C', 'R', 'L'][k])
        t(c, 12, min(6 + (f - 8) * 4, 20), 'd', 2, edge='Y' if f >= 12 and f % 2 else 'K')


def zz6_ticket(c, f):  # pull a ticket off the roll yourself; it tears off and shows the winning tile
    c.disc(6, 8, 5, 'R'); c.disc(6, 8, 2, 'r')
    pull = min(f * 2, 18)
    c.rect(6, 13, 6 + pull, 9, 'v')
    for x in range(10, 6 + pull, 8):
        c.rect(x, 13, 1, 9, 'w')
    if f >= 10:
        t(c, 18, 12, 'c', 3, edge='Y' if f % 2 else 'K')
        glint(c, f, (28, 26))


def zz7_selfie(c, f):  # a selfie: the phone flashes, and the photo shows you holding up the winning tile
    flash = f in (5, 6)
    c.box(17, 6, 12, 20, 'n', edge='K'); c.px(22, 7, 'S')
    c.disc(8, 12, 5, 'T'); c.rect(4, 18, 9, 10, 'B')
    c.rect(13, 14, 4, 3, 'T')
    if f >= 6:
        t(c, 19, 10, 'd', 4, edge='Y' if f % 2 else 'K')
    if flash:
        c.rect(0, 0, 31, 32, 'W')
        c.rect(17, 6, 12, 20, 'y')


def zz8_draw_straw(c, f):  # pull one straw from a bunch yourself: it is the long one, and the tile is on its end
    c.rect(9, 24, 13, 7, 'T')
    for k in range(5):
        h = 9 if k != 2 else 9
        c.rect(10 + k * 2, 24 - h, 1, h, 'y')
    pull = round(lerp(0, 14, clamp01((f - 3) / 6)))
    if f >= 3:
        c.rect(14, 15 - pull, 1, 20, 'Y')
    if f >= 10:
        t(c, 11, 0, 'c', 2, edge='Y' if f % 2 else 'K')


HEAVEN8 = [hv1_sunbeam_slide, hv2_deal_flash, hv3_start_flag, hv4_sunburst, hv5_cloud_lift, hv6_star_outline,
           hv7_skywriting, hv8_golden_rain]
CONCEAL8 = [cc1_blanket, cc2_burrow, cc3_masks, cc4_digit_wheels, cc5_shush, cc6_flashlight, cc7_into_wall,
            cc8_folding_screen]
MIXED8 = [mx1_soft_serve, mx2_candy_cane, mx3_coin_two_faces, mx4_sand_art, mx5_lava_lamp, mx6_tracks_merge,
          mx7_slide_together, mx8_palette]
SIMPLE8 = [sm1_carrot, sm2_volume_knob, sm3_tightrope, sm4_thermometer, sm5_uncouple, sm6_bookends, sm7_fence,
           sm8_slide_off]
PING8 = [pf1_bowling, pf2_steamroller, pf3_street_lamps, pf4_ladder, pf5_odometer, pf6_xylophone, pf7_skater,
         pf8_glider]
ZIMO8 = [zz1_sleeve, zz2_scratch_card, zz3_genie_lamp, zz4_pop_bubble, zz5_pinata, zz6_ticket, zz7_selfie,
         zz8_draw_straw]
SHEETS = {'heavenly_r2': HEAVEN8, 'concealed_r2': CONCEAL8, 'mixedsuit_r2': MIXED8, 'allsimples_r2': SIMPLE8,
          'pinghu_r2': PING8, 'zimo_r2': ZIMO8}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fns in SHEETS.items():
        s2.sheet(fns, 16, f'{out}/{name}.png')
    del water, arc
