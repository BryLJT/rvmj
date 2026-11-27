"""Badge options for the 7 UNCOMMON hands, 15 separate ideas each, 16 frames.

All Pungs, Mixed Suit, Men Qing, Hua Shang, All Simples, Ping Hu, Zi Mo.
Run:  python3 -I tools/others_uncommon.py <out_dir>
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import (t, big, digit, water, ground, glint, lerp, arc, clamp01, tri, face)  # noqa: E402

X3 = [5, 12, 19]
X4 = [2, 9, 16, 23]


def trio(c, x, y, s='d', n=3, edge='K'):
    """A pung drawn as three tiles stacked with 2 px peeks."""
    for b in (2, 1):
        c.rect(x, y - 2 * b, 7, 10, 'K'); c.rect(x + 1, y - 2 * b + 1, 5, 1, 'v')
    t(c, x, y, s, n, edge=edge)


# ======================= ALL PUNGS 碰碰胡 =======================
def ap1_ping_pong(c, f):  # a ping-pong ball goes "pong, pong" across the table; each bounce lands a pung
    c.rect(0, 22, 31, 2, 'G'); c.rect(15, 18, 1, 4, 'W'); c.rect(2, 24, 1, 7, 'S'); c.rect(28, 24, 1, 7, 'S')
    u = (f % 4) / 4
    x, y = arc((3 + (f // 4) * 8, 20), (11 + (f // 4) * 8, 20), u, 10)
    c.disc(round(x), round(y), 1.5, 'W')
    for k in range(min(f // 4, 3)):
        t(c, 3 + k * 9, 2, 'd', 3)


def ap2_ducklings(c, f):  # three identical ducklings waddle across in a row
    water(c, 24, f)
    for k in range(3):
        x = round(lerp(-8, 6, clamp01(f / 8))) + k * 9
        bob = (f + k) % 2
        c.disc(x + 3, 21 + bob, 3, 'y'); c.disc(x + 6, 17 + bob, 2, 'y')
        c.rect(x + 8, 17 + bob, 2, 1, 'O'); c.px(x + 6, 16 + bob, 'K')
    if f >= 10:
        glint(c, f, (27, 6))


def ap3_drum(c, f):  # a bass drum booms "pong"; each beat shows three matching tiles
    c.disc(15, 22, 8, 'R'); c.disc(15, 22, 6, 'v'); c.rect(7, 29, 17, 2, 'S')
    hit = f % 4 == 0
    c.line(24, 6 if not hit else 12, 18 if not hit else 17, 14 if not hit else 19, 'o')
    c.disc(17 if hit else 18, 15 if not hit else 19, 1.5, 'W')
    for k in range(min(f // 4 + 1, 3)):
        t(c, 2 + k * 9 if k < 2 else 23, 1, 'b', 6, edge='Y' if hit and k == f // 4 else 'K')
    if hit:
        c.ring(15, 22, 10, 'y')


def ap4_cards(c, f):  # three of a kind: three playing cards flip over and all show the same mark
    for k in range(3):
        x = 3 + k * 9
        up = f >= 2 + k * 3
        c.box(x, 8, 8, 13, 'W' if up else 'B', edge='K')
        if up:
            c.disc(x + 4, 14, 2, 'R'); c.px(x + 4, 17, 'R')
            c.px(x + 1, 9, 'R')
        else:
            c.rect(x + 2, 10, 4, 9, 'b')
    if f >= 12:
        glint(c, f, (27, 4), (3, 25))


def ap5_copier(c, f):  # a photocopier flashes and prints the same tile three times
    c.rect(3, 12, 25, 9, 'S'); c.rect(3, 11, 25, 1, 'W'); c.rect(5, 21, 21, 2, 's')
    flash = f % 4 == 1
    if flash:
        c.rect(5, 13, 21, 2, 'y')
    t(c, 12, 1, 'c', 7)
    for k in range(min(f // 4, 3)):
        t(c, 5 + k * 7 + 0, 22, 'c', 7)


def ap6_mirror(c, f):  # a tile stands between two mirrors and its reflections make a pung
    c.rect(2, 4, 3, 24, 'C'); c.rect(26, 4, 3, 24, 'C'); c.rect(2, 4, 1, 24, 'W'); c.rect(28, 4, 1, 24, 'W')
    t(c, 12, 11, 'd', 5)
    u = clamp01((f - 2) / 6)
    if u > 0:
        t(c, round(lerp(12, 5, u)), 11, 'd', 5, edge='B')
        t(c, round(lerp(12, 19, u)), 11, 'd', 5, edge='B')
    if f >= 12:
        glint(c, f, (15, 4))


def ap7_clone(c, f):  # a tile goes into a machine and three copies come out
    c.box(9, 6, 13, 18, 'S'); c.rect(11, 8, 9, 4, 'C' if f % 2 else 'b'); c.rect(13, 14, 5, 6, 'n')
    if f < 4:
        t(c, round(lerp(-6, 9, f / 4)), 14, 'b', 2)
    for k in range(3):
        if f >= 6 + k * 2:
            t(c, 3 + k * 9, 22, 'b', 2, edge='Y' if f >= 12 and f % 2 else 'K')


def ap8_pancakes(c, f):  # three pancakes are flipped onto a stack, one after another
    c.rect(6, 28, 19, 2, 'W')
    for k in range(3):
        u = f - k * 4
        if u < 0:
            continue
        y = 25 - k * 3 if u >= 3 else [6, 2, 12][u]
        c.rect(9, y, 13, 3, 'O'); c.rect(9, y, 13, 1, 'Y')
    if f >= 12:
        c.rect(14, 15, 3, 2, 'y'); c.rect(15, 17, 1, 2, 'y')


def ap9_triple_jump(c, f):  # an athlete does a triple jump: hop, skip, jump, landing in the sand
    c.rect(0, 27, 20, 2, 'o'); c.rect(20, 27, 11, 2, 'y')
    hops = [(2, 8), (8, 15), (15, 25)]
    k = min(f // 4, 2)
    u = (f % 4) / 4 if f < 12 else 1
    x, y = arc((hops[k][0], 24), (hops[k][1], 24), u, 8)
    c.disc(round(x), round(y) - 4, 1.5, 'T'); c.rect(round(x) - 1, round(y) - 2, 3, 3, 'R')
    c.line(round(x), round(y) + 1, round(x) - 2, round(y) + 3, 'b'); c.line(round(x), round(y) + 1, round(x) + 2, round(y) + 3, 'b')
    for j in range(min(f // 4, 3)):
        c.rect(hops[j][1] - 1, 26, 3, 1, 'K')
    for j in range(3):
        c.rect(4 + j * 9, 3, 5, 5, 'Y' if f >= 4 * (j + 1) else 's')


def ap10_trident(c, f):  # a trident's three prongs each spear an identical tile
    c.rect(15, 18, 1, 13, 'o')
    c.rect(7, 17, 17, 2, 'S')
    for x in (7, 15, 23):
        c.rect(x, 8, 1, 9, 'S'); c.px(x, 7, 'W')
    for k, x in enumerate((4, 12, 20)):
        if f >= 2 + k * 3:
            y = 4 if f >= 3 + k * 3 else -4
            t(c, x, y, 'c', 5, edge='Y' if f >= 12 and f % 2 else 'K')


def ap11_egg_carton(c, f):  # an egg carton opens: inside are rows of three matching tiles
    c.rect(1, 18, 29, 12, 'w')
    for k in range(4):
        c.disc(5 + k * 7, 22, 2, 'v')
    lid = min(f, 6)
    c.rect(1, 18 - lid * 2, 29, 2, 'w')
    if f >= 6:
        for k in range(3):
            t(c, 3 + k * 9, 8, 'd', 9)
    if f >= 12:
        glint(c, f, (27, 3))


def ap12_trampoline(c, f):  # three tiles bounce on a trampoline in step with each other
    c.rect(2, 26, 27, 1, 'K'); c.rect(3, 27, 1, 4, 'S'); c.rect(27, 27, 1, 4, 'S')
    h = [0, 4, 7, 9, 10, 9, 7, 4][f % 8]
    sag = 1 if h == 0 else 0
    c.rect(2, 26 + sag, 27, 1, 'K')
    for k in range(3):
        t(c, 5 + k * 7, 16 - h + sag, 'b', 4)


def ap13_gong(c, f):  # a big gong is struck: "pong", and the sound rings out in threes
    c.rect(4, 2, 23, 2, 'o'); c.rect(4, 2, 2, 28, 'o'); c.rect(25, 2, 2, 28, 'o')
    shake = 1 if f % 4 == 1 else 0
    c.disc(15 + shake, 15, 8, 'Y'); c.ring(15 + shake, 15, 8, 'o'); c.disc(15 + shake, 15, 3, 'o')
    hit = f % 4 == 0
    c.line(29, 26, 22 if hit else 26, 18 if hit else 21, 'T'); c.disc(22 if hit else 26, 18 if hit else 20, 1.5, 'R')
    for r in range(3):
        if f % 4 >= 1:
            c.ring(15, 15, 10 + r * 2 + (f % 4), 'y') if 10 + r * 2 + (f % 4) < 15 else None


def ap14_cookie_cutter(c, f):  # a cookie cutter stamps three identical tile-shaped cookies out of dough
    c.rect(0, 20, 31, 11, 'T')
    for k in range(3):
        if f >= 3 + k * 4:
            c.rect(3 + k * 9, 22, 7, 8, 'O'); c.rect(4 + k * 9, 23, 5, 6, 'Y')
            c.px(6 + k * 9, 25, 'o')
    k = min(f // 4, 2)
    down = [8, 3, 0, 6][f % 4] if f < 12 else 12
    c.rect(3 + k * 9, 14 - down + 8, 7, 1, 'S') if False else None
    c.box(3 + k * 9, 14 - down + 6, 7, 8, None, edge='S') if False else None
    x, y = 3 + k * 9, 20 - 8 - down
    c.rect(x, y, 7, 1, 'S'); c.rect(x, y, 1, 8, 'S'); c.rect(x + 6, y, 1, 8, 'S'); c.rect(x, y + 7, 7, 1, 'S')


def ap15_peapod(c, f):  # a pea pod splits open to show three peas, alike as three tiles in a pung
    open_ = min(f, 6) / 6
    for x in range(4, 28):
        h = round(5 * math.sqrt(max(0, 1 - ((x - 15.5) / 12) ** 2)))
        c.rect(x, 16 - h - round(4 * open_), 1, h, 'G')
        c.rect(x, 16 + round(1 * open_), 1, h, 'G')
    if open_ > 0.3:
        for k in range(3):
            c.disc(9 + k * 6, 16, 2.5, 'L'); c.px(8 + k * 6, 15, 'W')
    c.line(27, 14, 30, 10, 'G')
    if f >= 10:
        glint(c, f, (5, 4))


# ======================= MIXED SUIT 混一色 =======================
def ms1_whisk(c, f):  # a whisk stirs a bowl of dot tiles and honour tiles together
    c.rect(3, 18, 25, 2, 'S')
    for j in range(9):
        w = 25 - j * 2
        c.rect(15 - w // 2, 20 + j, w, 1, 'w')
    for k in range(5):
        a = f * 0.8 + k * 1.25
        x, y = 15 + 8 * math.cos(a), 19 + 2 * math.sin(a)
        c.rect(round(x) - 1, round(y) - 2, 3, 4, 'B' if k % 2 else 'R')
    wx = round(15 + 4 * math.cos(f * 0.8))
    c.line(wx, 18, wx + 6, 2, 'S'); c.ring(wx, 16, 2, 'S')


def ms2_blender(c, f):  # a blender spins: blue dot tiles and red dragon tiles swirl into one mix
    c.rect(9, 4, 13, 20, 'C'); c.rect(9, 4, 1, 20, 'W'); c.rect(21, 4, 1, 20, 'W')
    c.rect(7, 24, 17, 6, 'S'); c.disc(15, 27, 1.5, 'R' if f % 2 else 'r')
    for k in range(6):
        a = f * 1.1 + k * 1.05
        r = 4 - (f / 16) * 1
        x, y = 15 + r * math.cos(a), 14 + 7 * math.sin(a * 0.5 + k)
        c.rect(round(x), round(y), 2, 2, 'B' if k % 2 else 'R')
    c.rect(8, 2, 15, 2, 'K')


def ms3_two_paints(c, f):  # two paints, blue and red, swirl round each other in a pot
    c.disc(15, 16, 13, 'W')
    a0 = f * math.pi / 8
    for x in range(3, 28):
        for y in range(4, 29):
            dx, dy = x - 15, y - 16
            r = math.hypot(dx, dy)
            if r <= 12:
                a = math.atan2(dy, dx) - a0 + r * 0.25
                c.px(x, y, 'B' if math.sin(a) > 0 else 'R')
    c.ring(15, 16, 12.5, 'K')


def ms4_braid(c, f):  # two cords, blue and red, twist together into one braid
    for y in range(32):
        ph = y * 0.5 - f * 0.6
        xa = 15 + 5 * math.sin(ph)
        xb = 15 - 5 * math.sin(ph)
        front_a = math.cos(ph) > 0
        for (x, col) in (((xb, 'R'), (xa, 'B')) if front_a else ((xa, 'B'), (xb, 'R'))):
            c.rect(round(x) - 1, y, 3, 1, col)


def ms5_cocktail_shaker(c, f):  # a cocktail shaker shakes, then pours a two-colour drink into a glass
    sh = [0, 2, 0, -2][f % 4] if f < 8 else 0
    c.rect(5 + sh, 2, 8, 14, 'S'); c.rect(6 + sh, 0, 6, 2, 'S'); c.rect(5 + sh, 2, 1, 14, 'W')
    c.line(19, 14, 25, 14, 'W'); c.line(19, 14, 22, 22, 'W'); c.line(25, 14, 22, 22, 'W'); c.rect(22, 22, 1, 6, 'W'); c.rect(19, 28, 7, 1, 'W')
    if f >= 8:
        c.rect(13, 10, 9, 1, 'B')
        lvl = min(f - 7, 5)
        for j in range(lvl):
            c.rect(20 + j // 2, 20 - j, 5 - j // 2 * 2 if j < 4 else 1, 1, 'B' if j < 2 else 'R')


def ms6_yarn(c, f):  # two yarns, blue and red, are knitted together into one striped scarf
    rows = min(f + 1, 10)
    for j in range(rows):
        for x in range(7, 24, 2):
            c.rect(x, 28 - j * 2, 2, 2, 'B' if (j // 2) % 2 else 'R')
            c.px(x, 28 - j * 2, 'W' if False else ('b' if (j // 2) % 2 else 'r'))
    c.line(4, 4, 10, 30 - rows * 2, 'S'); c.line(27, 4, 21, 30 - rows * 2, 'S')
    c.disc(4, 4, 3, 'B'); c.disc(27, 4, 3, 'R')


def ms7_marbles(c, f):  # blue and red marbles pour into a jar and mix
    c.rect(7, 6, 1, 24, 'W'); c.rect(23, 6, 1, 24, 'W'); c.rect(7, 30, 17, 1, 'W'); c.rect(9, 4, 13, 2, 'o')
    rnd = random.Random(2)
    n = min(f * 3, 36)
    for k in range(n):
        x = 9 + (k % 7) * 2
        y = 28 - (k // 7) * 2
        c.rect(x, y, 2, 2, 'B' if rnd.random() < 0.5 else 'R')


def ms8_dj_mixer(c, f):  # a DJ slides the crossfader between a blue deck and a red deck
    c.box(0, 8, 31, 18, 'N', edge='S')
    for cx, col in ((7, 'B'), (23, 'R')):
        c.disc(cx, 15, 5, 'K'); c.ring(cx, 15, 5, 's')
        a = f * 0.8
        c.line(cx, 15, round(cx + 4 * math.cos(a)), round(15 + 4 * math.sin(a)), col)
    pos = 11 + round(9 * (0.5 + 0.5 * math.sin(f * math.pi / 8)))
    c.rect(11, 22, 10, 1, 's'); c.rect(pos - 1, 21, 3, 3, 'W')
    for k in range(5):
        c.rect(13 + k * 1, 11 + (k + f) % 3, 1, 3, 'L')


def ms9_zipper(c, f):  # a zipper pulls up and joins a blue side and a red side into one
    z = min(f * 2, 26)
    for y in range(2, 30):
        open_ = y < 30 - z
        gap = 3 if open_ else 0
        c.rect(1, y, 13 - gap, 1, 'B'); c.rect(17 + gap, y, 13 - gap, 1, 'R')
        if y % 2 == 0:
            c.px(14 - gap, y, 'S'); c.px(16 + gap, y + 1, 'S')
    y = 30 - z
    c.rect(13, y - 3, 5, 4, 'S'); c.rect(14, y + 1, 3, 3, 'S')


def ms10_shuffle(c, f):  # a riffle shuffle: two halves, blue tiles and red tiles, fall together interleaved
    for k in range(5):
        u = clamp01((f - k * 2) / 3)
        lx, rx = round(lerp(1, 8 + k * 0, u)), round(lerp(24, 16, u))
        ly = round(lerp(4 + k * 3, 26 - k * 4, u))
        ry = round(lerp(4 + k * 3, 24 - k * 4, u))
        c.rect(lx, ly, 8, 2, 'B'); c.rect(lx, ly, 8, 1, 'C')
        c.rect(rx, ry, 8, 2, 'R'); c.rect(rx, ry, 8, 1, 'P')


def ms11_two_rivers(c, f):  # a blue stream and a red stream meet and flow on as one
    for y in range(32):
        if y < 14:
            xa, xb = 4 + y // 2, 26 - y // 2
            c.rect(xa - 2, y, 5, 1, 'B'); c.rect(xb - 2, y, 5, 1, 'R')
        else:
            c.rect(10, y, 11, 1, 'B' if (y + f) % 4 < 2 else 'P')
            c.rect(15, y, 1, 1, 'R' if (y - f) % 3 == 0 else 'P')
    for k in range(3):
        c.px(4 + (f + k * 4) // 2 % 8, (f * 2 + k * 5) % 14, 'C')


def ms12_salad(c, f):  # a salad is tossed: blue and red tiles fly up out of the bowl and land mixed
    for j in range(8):
        w = 27 - j * 3
        c.rect(15 - w // 2, 22 + j, w, 1, 'o')
    for k in range(6):
        u = ((f + k * 2) % 8) / 8
        x, y = arc((8 + k * 3, 22), (6 + ((k * 5) % 16), 22), u, 16)
        c.rect(round(x), round(y), 3, 3, 'B' if k % 2 else 'R')


def ms13_puzzle_halves(c, f):  # two puzzle halves, a blue suit half and a red honour half, slide together
    u = clamp01(f / 8)
    lx = round(lerp(-6, 4, u)); rx = round(lerp(26, 16, u))
    c.rect(lx, 6, 12, 20, 'B'); c.disc(lx + 12, 16, 2.5, 'B')
    c.rect(rx, 6, 12, 20, 'R')
    for (x, y) in list(c.p):
        if c.p[(x, y)] == 'R' and (x - (lx + 12)) ** 2 + (y - 16) ** 2 <= 6.25:
            c.p[(x, y)] = 'B'
    t(c, lx + 2, 11, 'd', 5); t(c, rx + 3, 11, 'Z')
    if f >= 10:
        glint(c, f, (28, 3))


def ms14_checkerboard(c, f):  # squares drop in one by one, blue and red, until a checkerboard is complete
    order = sorted(((i, j) for i in range(4) for j in range(4)), key=lambda p: (p[0] + p[1], p[0]))
    for k, (i, j) in enumerate(order):
        if f >= k:
            c.rect(3 + i * 6, 3 + j * 6, 6, 6, 'B' if (i + j) % 2 else 'R')
    c.box(2, 2, 26, 26, None, edge='K') if False else None
    c.rect(2, 2, 26, 1, 'K'); c.rect(2, 27, 26, 1, 'K'); c.rect(2, 2, 1, 26, 'K'); c.rect(27, 2, 1, 26, 'K')


def ms15_bubble_tea(c, f):  # bubble tea is shaken: dark pearls and the milk tea swirl into one drink
    c.rect(9, 6, 13, 24, 'v'); c.rect(9, 6, 1, 24, 'W'); c.rect(8, 4, 15, 2, 'S'); c.rect(17, 0, 2, 6, 'R')
    sh = [0, 1, 0, -1][f % 4]
    for k in range(9):
        y = 27 - (k // 3) * 2 if f < 4 else 10 + ((k * 7 + f * 3) % 18)
        c.disc(11 + (k % 3) * 4 + sh, y, 1.2, 'D')
    c.rect(10, 6, 11, 2, 'T')


# ======================= MEN QING 门清 =======================
def mq1_door(c, f):  # a door swings shut on a hand of tiles: no one else gets in
    c.rect(5, 2, 21, 28, 'o'); c.rect(7, 4, 17, 26, 'n')
    for k, x in enumerate((8, 12, 16)):
        t(c, x, 18, 'b', 3 + k)
    w = round(lerp(2, 17, clamp01(f / 7)))
    c.rect(7, 4, w, 26, 'T'); c.rect(7 + w - 1, 4, 1, 26, 't')
    if w > 12:
        c.px(7 + w - 3, 17, 'Y')
    if f >= 10:
        glint(c, f, (28, 3))


def mq2_shutters(c, f):  # window shutters swing closed over a window of tiles
    c.rect(4, 6, 23, 20, 'n')
    for k in range(3):
        t(c, 6 + k * 7, 11, 'c', 2 + k)
    w = round(lerp(1, 11, clamp01(f / 7)))
    for side in (0, 1):
        x0 = 4 if side == 0 else 27 - w
        c.rect(x0, 6, w, 20, 'G')
        for y in range(8, 25, 3):
            c.rect(x0, y, w, 1, 'g')
    c.rect(3, 26, 25, 2, 'o')


def mq3_snail(c, f):  # a snail tucks itself back into its shell
    ground(c, 28, 'g', 'G')
    out = max(0, 8 - f) if f < 8 else 0
    c.rect(19, 23, 4 + out, 4, 'L'); c.rect(21 + out, 19, 2, 5, 'L'); c.px(22 + out, 18, 'K')
    for r in range(8, 0, -2):
        c.disc(14, 20, r, 'O' if r % 4 == 0 else 'o')
    c.disc(14, 20, 1.5, 'Y')
    if f >= 10:
        glint(c, f, (5, 6))


def mq4_umbrella(c, f):  # an umbrella pops open over the hand and keeps the rain of other players' tiles off
    for k in range(6):
        x = (k * 6 + f) % 31
        y = (f * 4 + k * 9) % 30
        if not (4 <= x <= 26 and y > 8):
            c.rect(x, y, 1, 2, 'C')
    open_ = min(f, 4) / 4
    w = round(lerp(2, 12, open_))
    for j in range(6):
        ww = round(w * math.sqrt(1 - (5 - j) / 6 * 0.7))
        c.rect(15 - ww, 6 + j, ww * 2 + 1, 1, 'R' if j % 2 else 'r')
    c.rect(15, 11, 1, 10, 'o')
    for k, x in enumerate((6, 12, 18)):
        t(c, x, 19, 'd', 4)


def mq5_hedgehog(c, f):  # a hedgehog curls up into a tight ball, spines out
    ground(c, 28, 'g', 'G')
    curl = min(f, 6) / 6
    for k in range(9):
        a = math.pi * (1.1 + k * 0.1 + curl * 0.0) - curl * k * 0.08
        a = math.pi + (k / 8) * math.pi * (1 + curl)
        c.line(15, 20, round(15 + 9 * math.cos(a)), round(20 + 9 * math.sin(a)), 't')
    c.disc(15, 20, 6, 'o')
    if curl < 1:
        c.rect(19, 21, 5, 3, 'T'); c.px(22, 21, 'K'); c.px(24, 22, 'K')


def mq6_drawbridge(c, f):  # a castle's drawbridge is pulled up and the gate is shut
    c.rect(4, 6, 23, 20, 'S')
    for x in range(4, 27, 4):
        c.rect(x, 3, 2, 3, 'S')
    c.rect(10, 13, 11, 13, 'n')
    water(c, 26, f)
    up = clamp01(f / 7)
    length = 12
    ang = up * math.pi / 2
    x2 = 15 + 0
    c.line(10, 25, round(10 + length * math.cos(ang) * 0) , 25, 'o') if False else None
    for w in range(11):
        x0 = 10 + w
        c.line(x0, 25, x0, round(25 - length * math.sin(ang)) if up > 0 else 25, 'o') if False else None
    h = round(12 * up)
    c.rect(10, 26 - h if h else 25, 11, max(h, 1), 'o')
    if h < 12:
        c.rect(10, 26, 11, 2 - 0, 'o') if h == 0 else c.line(10, 26, 20, 26 + (12 - h) // 2, 'o')
    c.line(12, 7, 12, 26 - h, 'K'); c.line(18, 7, 18, 26 - h, 'K')


def mq7_shoji(c, f):  # sliding paper doors glide shut
    c.rect(1, 3, 29, 25, 'T')
    w = round(lerp(4, 14, clamp01(f / 7)))
    for side in (0, 1):
        x0 = 2 if side == 0 else 29 - w
        c.rect(x0, 4, w, 23, 'v')
        for x in range(x0, x0 + w, 4):
            c.rect(x, 4, 1, 23, 't')
        for y in range(4, 27, 5):
            c.rect(x0, y, w, 1, 't')
    if w < 14:
        c.rect(2 + w, 4, 27 - 2 * w + 1, 23, 'n')
        t(c, 12, 12, 'd', 2)


def mq8_tent(c, f):  # tent flaps tie shut for the night
    tri(c, [(15, 3), (1, 28), (30, 28)], 'G')
    tri(c, [(15, 3), (9, 28), (21, 28)], 'n')
    close = clamp01(f / 7)
    xl = round(lerp(9, 15, close)); xr = round(lerp(21, 15, close))
    tri(c, [(15, 3), (9, 28), (xl, 28)], 'L'); tri(c, [(15, 3), (21, 28), (xr, 28)], 'L')
    if f >= 8:
        c.rect(14, 15, 3, 1, 'o'); c.rect(14, 20, 3, 1, 'o')
    ground(c, 29, 'g', 'G')


def mq9_shop_sign(c, f):  # a shop sign on a string flips from OPEN to CLOSED
    c.line(4, 2, 15, 0, 'S'); c.line(26, 2, 15, 0, 'S')
    w = [22, 14, 4, 14, 22][min(f // 2, 4)] if f < 10 else 22
    closed = f >= 5
    x = 15 - w // 2
    c.rect(x, 3, w + 1, 13, 'R' if closed else 'G')
    if w >= 20:
        if closed:
            for k, ch in enumerate('SHUT'):
                pass
            c.rect(x + 3, 7, 17, 1, 'W'); c.rect(x + 3, 11, 17, 1, 'W'); c.rect(x + 3, 7, 1, 5, 'W'); c.rect(x + 19, 7, 1, 5, 'W')
        else:
            c.rect(x + 3, 8, 17, 3, 'W')
    for k, xx in enumerate((6, 12, 18)):
        t(c, xx, 20, 'c', 5 + k)


def mq10_clam(c, f):  # a clam closes its shell on its pearl of a hand
    ground(c, 28, 'o', 'y')
    shut = clamp01(f / 7)
    c.disc(15, 22, 11, 'P'); c.rect(4, 22, 23, 6, None) if False else None
    for x in range(4, 27):
        h = round(7 * math.sqrt(max(0, 1 - ((x - 15) / 11.5) ** 2)))
        c.rect(x, 22, 1, h, 'P')
        lid = round(h * (1 - shut) * 1.5)
        c.rect(x, 22 - lid - h + h, 1, 1, 'R') if False else None
        top = 22 - round(h * (0.2 + 0.8 * (1 - shut)) * 1.6) if shut < 1 else 21
        c.rect(x, min(top, 21), 1, 22 - min(top, 21), 'P' if shut >= 1 else 'R')
    for (x, y) in list(c.p):
        if c.p[(x, y)] == 'R' and y < 21:
            pass
    if shut < 0.8:
        c.disc(15, 20, 2, 'W')
    for x in range(6, 25, 3):
        c.px(x, 22, 'r')


def mq11_sleep(c, f):  # a tile's eyes grow heavy and close; little z's float up
    c.box(8, 6, 15, 22, 'W'); c.rect(9, 25, 13, 2, 'G')
    shut = f >= 4
    for ex in (12, 18):
        if shut:
            c.rect(ex - 1, 14, 3, 1, 'K')
        else:
            c.rect(ex - 1, 13, 3, 3, 'K'); c.px(ex, 13, 'W')
    if f >= 6:
        for k in range(3):
            y = 8 - ((f + k * 3) % 9)
            if y > -2:
                s2.text(c, 'K', 22 + k * 2, y + 6, 'C') if False else None
                c.rect(22 + k * 2, y + 4, 3, 1, 'C'); c.line(24 + k * 2, y + 4, 22 + k * 2, y + 6, 'C'); c.rect(22 + k * 2, y + 6, 3, 1, 'C')


def mq12_garage(c, f):  # a roller shutter rolls down over the hand
    c.rect(3, 4, 25, 3, 'S'); c.rect(3, 7, 2, 23, 'S'); c.rect(26, 7, 2, 23, 'S')
    for k, x in enumerate((6, 12, 18)):
        t(c, x, 19, 'b', 7 + k % 2)
    h = round(lerp(0, 23, clamp01(f / 9)))
    for y in range(7, 7 + h):
        c.rect(5, y, 21, 1, 's' if y % 2 else 'S')
    if f >= 11:
        c.rect(14, 26, 3, 2, 'Y')


def mq13_cat_nap(c, f):  # a cat curls up on top of the hand and keeps it to itself
    for k, x in enumerate(X4):
        t(c, x, 20, 'd', 6, up=False)
    c.disc(15, 17, 7, 'O'); c.disc(21, 14, 4, 'O')
    tri(c, [(19, 11), (19, 8), (21, 10)], 'O'); tri(c, [(22, 10), (24, 8), (24, 11)], 'O')
    tail = round(2 * math.sin(f * 0.6))
    c.line(9, 18, 6, 14 + tail, 'O')
    c.rect(20, 14, 2, 1, 'K'); c.rect(23, 14, 1, 1, 'K')
    if f % 8 >= 4:
        c.rect(26, 6 - (f % 4), 3, 1, 'C')


def mq14_shield_bubble(c, f):  # a bubble of force field closes round the hand
    for k, x in enumerate(X3):
        t(c, x, 14, 'c', 1 + k * 4)
    sweep = clamp01(f / 8) * 2 * math.pi
    for k in range(200):
        a = -math.pi / 2 + sweep * k / 199
        c.px(round(15 + 14 * math.cos(a)), round(17 + 13 * math.sin(a)), 'C')
    if f >= 9:
        c.ring(15, 17, 13, 'C' if f % 2 else 'b')
        c.px(9, 8, 'W'); c.px(10, 7, 'W')


def mq15_blinds(c, f):  # venetian blinds tilt shut, slat by slat
    c.rect(2, 2, 27, 2, 'S')
    shut = clamp01(f / 7)
    for k in range(8):
        y = 5 + k * 3
        th = 1 + round(shut * 2)
        c.rect(3, y, 25, th, 'v')
        if th < 3:
            c.rect(3, y + th, 25, 3 - th, 'C')
    c.rect(26, 4, 1, 26, 'S'); c.disc(26, 30, 1, 'o')


# ======================= HUA SHANG 花上自摸 =======================
def hs1_flip(c, f):  # a flower tile flips over and the winning tile is under it
    w = [11, 11, 11, 8, 4, 1, 4, 8, 11][min(f, 8)]
    x = 15 - w // 2
    if f < 5:
        c.rect(x, 7, w, 16, 'K'); c.rect(x + 1, 8, max(w - 2, 0), 14, 'W')
        if w >= 11:
            c.disc(15, 13, 3, 'R'); c.px(15, 13, 'Y'); c.rect(15, 16, 1, 5, 'G')
    else:
        c.rect(x, 7, w, 16, 'Y' if f >= 9 and f % 2 else 'K'); c.rect(x + 1, 8, max(w - 2, 0), 14, 'W')
        if w >= 11:
            digit(c, 8, 15, 11, 'K', 1); c.rect(13, 17, 5, 3, 'R')


def hs2_seasons(c, f):  # one tile cycles through the four flowers: plum, orchid, chrysanthemum, bamboo
    k = min(f // 3, 4)
    c.box(8, 3, 15, 22, 'W'); c.rect(9, 22, 13, 2, 'G')
    cols = ['P', 'B', 'Y', 'G', 'R']
    if k < 4:
        c.disc(15, 11, 4, cols[k]); c.disc(15, 11, 1.5, 'Y' if k != 2 else 'O'); c.rect(15, 15, 1, 6, 'G')
    else:
        digit(c, 8, 15, 8, 'K', 2); c.rect(12, 19, 7, 2, 'R')
    for j in range(4):
        c.rect(7 + j * 5, 27, 3, 3, cols[j] if j <= k else 's')


def hs3_pot_lift(c, f):  # a flowerpot is lifted, and the winning tile is sitting underneath
    up = min(max(f - 3, 0) * 3, 14)
    t(c, 12, 19, 'd', 6, edge='Y' if f >= 9 and f % 2 else 'K')
    for j in range(10):
        w = 13 - j // 3
        c.rect(15 - w // 2, 18 - up + j, w, 1, 'o' if j else 't')
    c.rect(15, 10 - up, 1, 8, 'G'); c.disc(15, 8 - up, 3, 'P'); c.px(15, 8 - up, 'Y')
    ground(c, 29, 't', 'G')


def hs4_pull_flower(c, f):  # a flower is pulled up out of the ground, and the winning tile comes up on its roots
    up = min(max(f - 2, 0) * 2, 14)
    ground(c, 22, 't', 'G')
    c.rect(15, 6 - up + 6, 1, 10, 'G'); c.disc(15, 8 - up + 2, 3, 'R'); c.px(15, 10 - up, 'Y')
    t(c, 12, 22 - up, 'b', 3, edge='Y' if up >= 14 and f % 2 else 'K')
    c.line(13, 32 - up, 12, 34 - up, 'o'); c.line(17, 32 - up, 19, 34 - up, 'o')


def hs5_orchid(c, f):  # an orchid opens, and a winning tile is held in its centre
    c.rect(15, 20, 1, 11, 'G'); c.line(15, 26, 10, 22, 'L'); c.line(15, 27, 21, 23, 'L')
    op = min(f, 8) / 8
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        r = 3 + 6 * op
        c.disc(round(15 + r * math.cos(a)), round(12 + r * math.sin(a)), 2 + op * 2, 'P')
    if op >= 1:
        t(c, 12, 7, 'c', 3, edge='Y' if f % 2 else 'K')


def hs6_chrysanthemum(c, f):  # a chrysanthemum unfurls ring after ring of petals
    rings = min(f // 3 + 1, 4)
    for rr in range(rings, 0, -1):
        r = rr * 3
        for k in range(12):
            a = k * math.pi / 6 + rr * 0.3
            c.line(15, 15, round(15 + r * math.cos(a)), round(15 + r * math.sin(a)), 'Y' if rr % 2 else 'O')
    c.disc(15, 15, 2, 'o')
    if f >= 12:
        glint(c, f, (28, 3))


def hs7_wall_end(c, f):  # a flower is drawn, so a replacement tile comes from the end of the wall, and it wins
    for x in range(1, 30, 4):
        c.rect(x, 2, 4, 6, 'K'); c.rect(x + 1, 3, 2, 4, 'G')
    t(c, 3, 19, 'f', 1)
    u = clamp01((f - 3) / 5)
    if f >= 3:
        x, y = lerp(26, 19, u), lerp(2, 19, u)
        t(c, round(x), round(y), 'd', 4, up=f >= 8, edge='Y' if f >= 9 and f % 2 else 'K')
        c.line(10, 24, 17, 24, 'y') if f >= 9 else None


def hs8_petals_count(c, f):  # petals come off a daisy one by one: "win, no win, win..." and it ends on win
    n = max(8 - f, 0)
    for k in range(n):
        a = k * math.pi / 4
        c.disc(round(15 + 6 * math.cos(a)), round(13 + 6 * math.sin(a)), 2.4, 'W')
    c.disc(15, 13, 3, 'Y'); c.rect(15, 17, 1, 13, 'G')
    if 0 < f <= 8:
        a = (8 - f) * math.pi / 4
        c.disc(round(15 + 10 * math.cos(a)), round(13 + 10 * math.sin(a) + f % 3), 1.5, 'W')
    if f >= 9:
        t(c, 20, 18, 'd', 2, edge='Y' if f % 2 else 'K')


def hs9_hopping_tile(c, f):  # the flower tile hops along and lands in the hand as the winning tile
    for k, x in enumerate((2, 9, 16)):
        t(c, x, 20, 'b', 5 + k)
    if f < 9:
        u = (f % 3) / 3
        x0 = 30 - (f // 3) * 2 - 2
        x, y = arc((x0, 10), (x0 - 2, 10), u, 5)
        t(c, round(x) - 6, round(y), 'f', 1)
    else:
        t(c, 23, 20, 'd', 9, edge='Y' if f % 2 else 'K')
        glint(c, f, (27, 8))


def hs10_snowflake(c, f):  # a snowflake falls, turns into a winter-plum flower, then into the winning tile
    y = min(f * 2, 12)
    if f < 6:
        for k in range(6):
            a = k * math.pi / 3 + f * 0.3
            c.line(15, 4 + y, round(15 + 5 * math.cos(a)), round(4 + y + 5 * math.sin(a)), 'W')
    elif f < 10:
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.disc(round(15 + 4 * math.cos(a)), round(16 + 4 * math.sin(a)), 2.2, 'P')
        c.disc(15, 16, 1.5, 'Y')
    else:
        t(c, 12, 11, 'c', 9, edge='Y' if f % 2 else 'K')
    ground(c, 29, 'W', 'W')


def hs11_petal_rain(c, f):  # pink petals swirl down and gather into the shape of a tile
    tgt = [(x, y) for x in range(11, 20) for y in (8, 21)] + [(x, y) for x in (11, 19) for y in range(8, 22)]
    rnd = random.Random(4)
    u = clamp01(f / 10)
    for k, (tx, ty) in enumerate(tgt[::2]):
        sx, sy = rnd.randint(0, 30), rnd.randint(-10, 5)
        x = lerp(sx, tx, u) + (1 - u) * 3 * math.sin(f + k)
        y = lerp(sy, ty, u)
        c.px(round(x), round(y), 'P' if k % 2 else 'R')
    if f >= 11:
        c.box(11, 8, 9, 14, 'W', edge='P'); c.disc(15, 14, 2, 'R'); c.px(15, 14, 'Y')


def hs12_flower_clock(c, f):  # a flower clock: the hand sweeps round the petals and stops on win
    for k in range(12):
        a = k * math.pi / 6
        c.disc(round(15 + 11 * math.cos(a)), round(15 + 11 * math.sin(a)), 2.2, 'P' if k % 3 else 'R')
    c.disc(15, 15, 8, 'G'); c.disc(15, 15, 1.5, 'Y')
    a = -math.pi / 2 + min(f, 12) / 12 * 2 * math.pi
    c.line(15, 15, round(15 + 7 * math.cos(a)), round(15 + 7 * math.sin(a)), 'K')
    if f >= 12:
        c.disc(15, 4, 3, 'Y')


def hs13_bulb(c, f):  # a bulb underground sends up a shoot, and a tile blooms at its tip
    ground(c, 16, 't', 'G')
    c.disc(15, 25, 3, 'v'); c.line(15, 28, 13, 31, 'o'); c.line(15, 28, 17, 31, 'o')
    h = min(f * 2, 16)
    c.rect(15, 22 - h, 1, h, 'G')
    if f >= 9:
        t(c, 12, 0, 'd', 7, edge='Y' if f % 2 else 'K')
    if f >= 5:
        c.line(15, 12, 18, 9, 'L')


def hs14_bouquet_toss(c, f):  # a bouquet is tossed over a shoulder and caught; the catch is the winning tile
    if f < 8:
        x, y = arc((3, 22), (22, 12), f / 8, 14)
        c.disc(round(x), round(y), 3, 'R'); c.disc(round(x) + 1, round(y) - 1, 1.5, 'P'); c.rect(round(x), round(y) + 2, 1, 3, 'G')
    else:
        t(c, 20, 6, 'd', 3, edge='Y' if f % 2 else 'K')
        c.disc(23, 4, 2, 'R')
    c.rect(21, 18, 5, 2, 'T'); c.rect(23, 20, 1, 9, 'v'); c.disc(23, 25, 3, 'W')


def hs15_flower_door(c, f):  # a door painted with a flower swings open on the winning tile behind it
    c.rect(6, 2, 19, 28, 'o')
    t(c, 12, 10, 'c', 6, edge='Y' if f >= 9 and f % 2 else 'K')
    w = round(lerp(17, 2, clamp01((f - 2) / 6)))
    c.rect(7, 3, w, 27, 'R')
    if w > 10:
        c.disc(7 + w // 2, 12, 3, 'P'); c.px(7 + w // 2, 12, 'Y'); c.rect(7 + w // 2, 15, 1, 6, 'G')
    c.px(7 + w - 2, 17, 'Y')


# ======================= ALL SIMPLES 断幺 =======================
def as1_scissors(c, f):  # scissors snip the 1 and the 9 off both ends of the row, leaving only the middle
    for k, n in enumerate((1, 4, 6, 9)):
        x = X4[k]
        if (n == 1 and f >= 6) or (n == 9 and f >= 11):
            dy = min((f - (6 if n == 1 else 11)) * 4, 12)
            t(c, x, 14 + dy, 'c', n)
        else:
            t(c, x, 14, 'c', n)
    k = 0 if f < 7 else 1
    x = 8 if k == 0 else 22
    o = (f % 3)
    c.line(x - 3, 4 + o, x + 3, 12 - o, 'S'); c.line(x + 3, 4 + o, x - 3, 12 - o, 'S')
    c.ring(x - 3, 3, 1.5, 'R'); c.ring(x + 3, 3, 1.5, 'R')


def as2_bouncer(c, f):  # a bouncer at the door waves the 1, the 9 and the honours away; 2 to 8 go in
    c.rect(22, 2, 9, 28, 'n'); c.rect(21, 2, 1, 28, 'o')
    c.disc(16, 8, 3, 'T'); c.rect(13, 11, 7, 10, 'K'); c.rect(14, 21, 2, 8, 'K'); c.rect(17, 21, 2, 8, 'K')
    seq = [('c', 5, True), ('c', 1, False), ('c', 7, True), ('Z', 0, False)]
    k = min(f // 4, 3)
    u = (f % 4) / 3
    s, n, ok = seq[k]
    if ok:
        x = lerp(0, 23, u)
    else:
        x = lerp(0, 6, u) if u < 0.7 else lerp(6, -4, (u - 0.7) / 0.3)
    t(c, round(x), 18, s, n if n else 1)
    c.line(19, 13, 22 if ok else 24, 11 if ok else 15, 'T')


def as3_ruler(c, f):  # a ruler slides under the tiles and marks the middle section: only 2 to 8 count
    c.rect(0, 22, 31, 6, 'Y')
    for x in range(0, 31, 3):
        c.rect(x, 22, 1, 2 if x % 6 else 3, 'K')
    for k, n in enumerate((2, 5, 8)):
        t(c, X3[k], 10, 'd', n, edge='Y' if f >= 10 and f % 2 else 'K')
    if f >= 4:
        a = min(f - 4, 5)
        c.rect(5, 26, a * 2, 1, 'R'); c.rect(25 - a * 2, 26, a * 2, 1, 'R')


def as4_number_line(c, f):  # the numbers 1 to 9 light up, then the 1 and the 9 fade away
    for n in range(1, 10):
        row, k = (0, n - 1) if n <= 5 else (1, n - 6)
        x = 3 + k * 6 + (3 if row else 0)
        y = 8 + row * 10
        end = n in (1, 9)
        if f < 6:
            col = 'Y' if n <= f + 4 else 's'
        else:
            col = ('D' if f >= 8 else 's') if end else 'Y'
        s2.text(c, str(n), x, y, col)
    if f >= 10:
        c.rect(3, 26, 25, 1, 'Y')
        glint(c, f, (28, 3))


def as5_crusts(c, f):  # the crusts are cut off a sandwich: the ends go, the middle stays
    cut = f >= 4
    for k in range(5):
        x = 3 + k * 5
        end = k in (0, 4)
        dx = (-1 if k == 0 else 1) * min(max(f - 4, 0) * 2, 6) if end else 0
        c.rect(x + dx, 9, 5, 14, 'T' if end else 'v')
        c.rect(x + dx, 9, 5, 1, 'o')
        if not end:
            c.rect(x, 14, 5, 2, 'G'); c.rect(x, 17, 5, 1, 'R')
    if not cut:
        c.line(8, 4, 8, 27, 'S') if f % 2 else c.line(23, 4, 23, 27, 'S')


def as6_hedge(c, f):  # garden shears trim both ends off a hedge, leaving a neat middle
    ground(c, 28, 't', 'G')
    left = min(f, 8) // 2
    for x in range(1 + left, 30 - left):
        h = 12 + (3 if (x * 7) % 5 < 2 else 0)
        c.rect(x, 28 - h, 1, h, 'G' if x % 3 else 'g')
    sx = 2 + left if f % 2 else 28 - left
    c.line(sx - 2, 6, sx + 2, 12, 'S'); c.line(sx + 2, 6, sx - 2, 12, 'S')


def as7_bullseye(c, f):  # darts fly in: the ones at the edges miss, the last one hits the middle
    for r, col in ((13, 'W'), (10, 'R'), (7, 'W'), (4, 'R'), (2, 'Y')):
        c.disc(15, 15, r, col)
    hits = [(4, 4), (27, 26), (15, 15)]
    for k, (x, y) in enumerate(hits):
        if f >= 3 + k * 4:
            c.line(x, y, x + 4, y - 4, 'o'); c.px(x, y, 'K')
    if f >= 11:
        glint(c, f, (27, 4))


def as8_no_entry(c, f):  # no-entry signs drop over the 1 and the 9; the middle tiles stay lit
    for k, n in enumerate((1, 3, 7, 9)):
        t(c, X4[k], 14, 'c', n, edge='Y' if n in (3, 7) and f >= 10 and f % 2 else 'K')
    for k, (x, n) in enumerate(((5, 1), (26, 9))):
        if f >= 3 + k * 4:
            d = min(f - 3 - k * 4, 2)
            y = 8 + d * 4
            c.disc(x, y, 4, 'R'); c.rect(x - 2, y, 5, 1, 'W')


def as9_piano(c, f):  # only the middle keys of a piano are played
    for k in range(9):
        x = 1 + k * 3 + (k // 1) * 0
        pressed = 1 <= k <= 7 and (f % 8) == k
        c.rect(x, 12, 3, 16, 'v' if pressed else 'W')
        c.rect(x, 12, 1, 16, 'w')
        if k in (0, 8):
            c.rect(x, 12, 3, 16, 's')
    for k in (1, 2, 4, 5, 6):
        c.rect(1 + k * 3 - 1, 12, 2, 9, 'K')
    if f % 8 in range(1, 8):
        c.rect(1 + (f % 8) * 3, 4 - (f % 3), 2, 3, 'C')


def as10_goldilocks(c, f):  # three bowls: too hot, too cold, and the middle one just right
    for k, (x, ok) in enumerate(((1, 0), (11, 1), (21, 0))):
        for j in range(6):
            w = 9 - j // 2 * 2
            c.rect(x + (9 - w) // 2, 20 + j, w, 1, 'o')
        if f >= 2 + k * 4:
            if k == 0:
                for s in range(2):
                    c.px(x + 3 + s * 3, 16 - (f % 3), 'W')
            if k == 2:
                c.rect(x + 2, 18, 5, 2, 'C')
            if k == 1:
                c.rect(x + 2, 19, 5, 1, 'Y')
                if f >= 10:
                    glint(c, f, (x + 4, 12))


def as11_elevator(c, f):  # a lift skips floors 1 and 9 and stops at every floor between
    c.rect(10, 1, 11, 30, 'S'); c.rect(11, 2, 9, 28, 'n')
    floor = 2 + min(f // 2, 6)
    y = 28 - (floor - 1) * 3
    c.rect(12, y - 3, 7, 4, 'Y')
    for n in range(1, 10):
        yy = 28 - (n - 1) * 3
        c.rect(23, yy, 2, 1, 'Y' if 2 <= n <= 8 and n <= floor else ('D' if n in (1, 9) else 's'))
    s2.text(c, str(floor), 3, 12, 'Y')


def as12_mouse_cheese(c, f):  # a mouse nibbles both ends off a bar of cheese
    eaten = min(f // 2, 5)
    for x in range(3 + eaten, 28 - eaten):
        c.rect(x, 14, 1, 8, 'Y')
    for (x, y) in ((10, 16), (16, 18), (21, 15)):
        if 3 + eaten <= x < 28 - eaten:
            c.disc(x, y, 1, 'O')
    mx = 1 + eaten if f % 4 < 2 else 29 - eaten
    c.disc(mx, 24, 2, 's'); c.px(mx + (1 if mx < 15 else -1), 23, 'K'); c.disc(mx, 21, 1, 'P')


def as13_lane(c, f):  # a car drives down the middle of the road, between the edge lines
    c.rect(0, 0, 31, 32, 'N')
    c.rect(2, 0, 1, 32, 'W'); c.rect(28, 0, 1, 32, 'W')
    for y in range(-4, 32, 8):
        c.rect(15, (y + f * 2) % 36 - 4, 1, 4, 'Y')
    c.rect(9, 16, 6, 9, 'R'); c.rect(10, 18, 4, 3, 'C')
    c.rect(8, 17, 1, 2, 'K'); c.rect(15, 17, 1, 2, 'K'); c.rect(8, 22, 1, 2, 'K'); c.rect(15, 22, 1, 2, 'K')


def as14_eraser(c, f):  # an eraser rubs out the 1 and the 9 from a row of numbers
    c.rect(0, 9, 31, 14, 'v')
    for k, n in enumerate((1, 3, 5, 7, 9)):
        x = 2 + k * 6
        gone = (n == 1 and f >= 7) or (n == 9 and f >= 13)
        if not gone:
            s2.text(c, str(n), x, 13, 'K')
    ex = 3 if f < 8 else 27
    if f < 14:
        c.rect(ex - 3 + (f % 2), 6, 7, 5, 'P'); c.rect(ex - 3 + (f % 2), 6, 7, 1, 'R')
        for k in range(2):
            c.px(ex + k * 2, 24 + (f % 2), 'w')


def as15_accordion(c, f):  # an accordion squeezes in from both ends, keeping only its middle
    sq = [0, 2, 4, 6, 6, 4, 2, 0][f % 8]
    c.rect(1 + sq, 8, 5, 16, 'R'); c.rect(25 - sq, 8, 5, 16, 'R')
    for x in range(6 + sq, 25 - sq):
        c.rect(x, 8 + (x % 2), 1, 16 - (x % 2) * 2, 'v' if x % 2 else 'w')
    for y in range(10, 22, 3):
        c.px(3 + sq, y, 'W'); c.px(27 - sq, y, 'W')


# ======================= PING HU 平胡 =======================
def ph1_level(c, f):  # a spirit level: the bubble wanders, then settles dead centre. Flat.
    tilt = [3, 2, 1, 0, -1, -1, 0, 0][min(f, 7)] if f < 8 else 0
    c.box(1, 13 + 0, 29, 8, 'Y')
    c.rect(9, 14, 13, 6, 'L'); c.rect(14, 14, 1, 6, 'K'); c.rect(17, 14, 1, 6, 'K')
    c.disc(15 + tilt * 2, 17, 1.6, 'W')
    if f >= 9:
        glint(c, f, (15, 7))
    c.rect(1, 25, 29, 1, 'S')


def ph2_train(c, f):  # a little train of three cars, a run of 1-2-3, rolls along flat track
    c.rect(0, 26, 31, 1, 'S')
    for x in range(0, 31, 4):
        c.rect((x - f) % 32, 27, 2, 1, 'o')
    x0 = round(lerp(-20, 4, clamp01(f / 8)))
    for k in range(3):
        x = x0 + k * 9
        c.rect(x, 16, 8, 9, ['R', 'B', 'G'][k]); c.rect(x + 2, 18, 4, 4, 'W')
        digit(c, k + 1, x + 4, 18, 'K')
        c.disc(x + 2, 25, 1.2, 'K'); c.disc(x + 6, 25, 1.2, 'K')
    if f >= 9:
        c.rect(x0 + 24, 12 - (f % 2), 2, 2, 'w')


def ph3_iron(c, f):  # an iron presses a crumpled tile flat
    u = clamp01(f / 8)
    x = round(lerp(28, 6, u))
    for k in range(13):
        wob = 0 if (8 + k) < x - 0 and False else (round(1.5 * math.sin(k * 1.7)) if 8 + k > x + 12 else 0)
        c.rect(9 + k, 18 + wob, 1, 8, 'W')
    c.rect(9, 26, 13, 1, 'G')
    tri(c, [(x, 13), (x + 14, 13), (x + 14, 18)], 'S')
    c.rect(x + 2, 9, 10, 4, 'C'); c.rect(x + 4, 7, 6, 2, 'o')
    if f >= 10:
        glint(c, f, (5, 6))


def ph4_rolling_pin(c, f):  # a rolling pin rolls a lump of dough out flat
    u = clamp01(f / 9)
    h = round(lerp(9, 3, u)); w = round(lerp(9, 25, u))
    c.rect(15 - w // 2, 26 - h, w, h, 'v')
    c.rect(0, 26, 31, 4, 'o')
    px = round(lerp(4, 26, (f % 6) / 5))
    c.rect(px - 7, 26 - h - 4, 15, 4, 'T'); c.rect(px - 9, 26 - h - 3, 2, 2, 't'); c.rect(px + 8, 26 - h - 3, 2, 2, 't')


def ph5_pulse(c, f):  # a pulse line runs calm and steady across a little screen
    c.box(1, 6, 29, 20, 'n', edge='S')
    for x in range(2, 29):
        y = 16
        ph = (x - f * 2) % 14
        if ph == 5:
            y = 13
        elif ph == 6:
            y = 19
        c.px(x, y, 'L')
    c.px((f * 2) % 27 + 2, 16, 'W')


def ph6_skip_stone(c, f):  # a flat stone skips three times across calm water
    water(c, 22, 0, 'b', 'C')
    hops = [(2, 8), (8, 16), (16, 26)]
    k = min(f // 4, 2)
    u = (f % 4) / 4 if f < 12 else 1
    x, y = arc((hops[k][0], 20), (hops[k][1], 20), u, 8 - k * 2)
    c.rect(round(x) - 1, round(y), 3, 2, 'W'); c.rect(round(x) - 1, round(y) + 1, 3, 1, 'S')
    for j in range(min(f // 4, 3)):
        c.ring(hops[j][1], 22, 2, 'W') if f % 4 < 2 else None


def ph7_counting(c, f):  # a hand counts one, two, three; a run in order
    n = min(f // 4 + 1, 3)
    c.rect(8, 18, 15, 12, 'T')
    for k in range(4):
        up = k < n
        c.rect(9 + k * 4, 6 if up else 14, 3, 12 if up else 4, 'T')
        c.rect(9 + k * 4, 6 if up else 14, 3, 1, 'v')
    c.rect(23, 20, 4, 3, 'T')
    digit(c, n, 4, 4, 'Y', 2)


def ph8_hopscotch(c, f):  # a hopscotch grid of 4, 5, 6 is hopped through in order
    for k in range(3):
        y = 22 - k * 9
        c.box(10, y, 11, 9, None, edge='W') if False else None
        c.rect(10, y, 11, 1, 'W'); c.rect(10, y + 8, 11, 1, 'W'); c.rect(10, y, 1, 9, 'W'); c.rect(20, y, 1, 9, 'W')
        digit(c, 4 + k, 15, y + 2, 'Y' if f >= k * 4 + 2 else 's')
    k = min(f // 4, 2)
    y = 26 - k * 9 - (2 if f % 4 < 2 else 0)
    c.disc(6, y, 2, 'R')


def ph9_metronome(c, f):  # a metronome ticks back and forth, perfectly even
    tri(c, [(9, 30), (21, 30), (15, 3)], 'o')
    tri(c, [(12, 28), (18, 28), (15, 9)], 'v')
    a = math.radians(25 * math.sin(f * math.pi / 4))
    x2, y2 = 15 + 18 * math.sin(a), 27 - 18 * math.cos(a)
    c.line(15, 27, round(x2), round(y2), 'K')
    c.rect(round(15 + 11 * math.sin(a)) - 1, round(27 - 11 * math.cos(a)) - 1, 3, 2, 'Y')


def ph10_graph_line(c, f):  # a pen draws a perfectly straight line across squared paper
    c.rect(0, 2, 31, 28, 'W')
    for x in range(0, 31, 4):
        c.rect(x, 2, 1, 28, 'C')
    for y in range(2, 30, 4):
        c.rect(0, y, 31, 1, 'C')
    x = min(f * 2 + 2, 28)
    c.rect(2, 17, x - 2, 1, 'B')
    c.line(x, 17, x + 5, 10, 'K'); c.line(x + 1, 17, x + 6, 10, 'R')


def ph11_zen_rake(c, f):  # a rake draws calm, straight lines through the sand of a zen garden
    c.rect(0, 0, 31, 32, 'v')
    rows = min(f // 2 + 1, 6)
    for k in range(rows):
        c.rect(1, 4 + k * 4, 29, 1, 'w')
    c.disc(22, 22, 4, 'S'); c.disc(21, 21, 1.5, 's')
    y = 4 + (rows - 1) * 4
    c.rect(4 + (f % 2) * 4, y - 1, 9, 1, 'o'); c.line(8 + (f % 2) * 4, y - 1, 14 + (f % 2) * 4, y - 6, 'o')


def ph12_paper_plane(c, f):  # a paper plane glides level across the sky
    x = round(lerp(-10, 22, clamp01(f / 12)))
    y = 14 + (1 if f % 4 < 2 else 0)
    tri(c, [(x, y), (x + 10, y + 2), (x, y + 4)], 'W')
    tri(c, [(x + 2, y + 2), (x + 10, y + 2), (x + 3, y + 6)], 'v')
    for k in range(3):
        c.rect(x - 4 - k * 3, y + 2, 2, 1, 'C')


def ph13_escalator(c, f):  # an escalator carries a run of tiles up, step by step, smooth and even
    for k in range(7):
        sx = (k * 4 + f) % 28
        x = 1 + sx
        y = 28 - sx
        c.rect(x, y, 5, 2, 'S')
    c.line(1, 26, 29, -2, 'K')
    for k in range(3):
        sx = (k * 8 + f) % 28
        t(c, 1 + sx, 18 - sx, 'c', 4 + k)


def ph14_bike(c, f):  # a bike rolls along a flat road, wheels turning
    c.rect(0, 26, 31, 1, 'S')
    for cx in (8, 22):
        c.ring(cx, 21, 5, 'K')
        a = f * 0.7
        c.line(cx, 21, round(cx + 4 * math.cos(a)), round(21 + 4 * math.sin(a)), 's')
    c.line(8, 21, 15, 21, 'R'); c.line(15, 21, 12, 13, 'R'); c.line(12, 13, 20, 13, 'R'); c.line(20, 13, 22, 21, 'R'); c.line(15, 21, 20, 13, 'R')
    c.rect(10, 11, 4, 1, 'K'); c.rect(19, 11, 3, 1, 'S')
    for y in (9, 13):
        c.rect((y * 3 - f * 3) % 31, y - 6, 4, 1, 'w')


def ph15_marching(c, f):  # a marching band of tiles in perfect step: left, right, left
    for k in range(4):
        x = X4[k]
        step = (f // 2 + k) % 2
        t(c, x, 10 - step, 'b', 2 + k)
        c.rect(x + 1, 20 - step, 2, 3 + step, 'K'); c.rect(x + 4, 20 - (1 - step), 2, 3 + (1 - step), 'K')
    c.rect(0, 25, 31, 1, 'S')


# ======================= ZI MO 自摸 =======================
def zm1_thumb(c, f):  # a thumb rubs the face of a freshly drawn tile and feels that it wins
    t(c, 12, 9, 'd', 8, up=f >= 8, edge='Y' if f >= 9 and f % 2 else 'K')
    rub = [0, 1, 2, 1][f % 4] if f < 8 else 0
    c.rect(10 + rub, 13, 11, 7, 'T'); c.rect(10 + rub, 13, 11, 1, 'v')
    c.rect(4, 15, 7, 12, 'T')
    if f >= 8:
        for (x, y) in list(c.p):
            if c.p[(x, y)] == 'T':
                del c.p[(x, y)]
        c.rect(4, 22, 9, 8, 'T')
        glint(c, f, (26, 5))


def zm2_fingerprint(c, f):  # a fingerprint scanner reads a thumbprint, and the light goes green
    c.box(4, 4, 23, 24, 'n', edge='S')
    for r in range(2, 10, 2):
        c.ring(15, 16, r, 'C' if f >= r else 's')
    y = 6 + (f * 2) % 20 if f < 10 else 16
    if f < 10:
        c.rect(5, y, 21, 1, 'C')
    c.disc(24, 7, 1.5, 'L' if f >= 10 else 'R')


def zm3_tap(c, f):  # a finger taps the winning tile and a ring of light spreads out
    t(c, 12, 14, 'c', 6, edge='Y' if f >= 6 and f % 2 else 'K')
    d = [6, 4, 2, 0, 0, 2, 4, 6][f % 8] if f < 6 else 4
    c.rect(14, 0 + d, 3, 10, 'T'); c.rect(14, 0 + d, 3, 1, 'v')
    if f >= 3:
        r = min(f - 2, 10)
        c.ring(15, 19, r + 4, 'y') if r + 4 < 15 else None


def zm4_vending(c, f):  # press the button on a vending machine and a winning tile drops out
    c.box(4, 1, 23, 30, 'R')
    c.rect(6, 3, 13, 18, 'C')
    for k in range(3):
        t(c, 6 + k * 5, 4 + 0, 'd', 2 + k, edge='K') if False else c.rect(7 + k * 4, 5, 3, 4, 'W')
        c.rect(7 + k * 4, 12, 3, 4, 'W')
    c.rect(21, 6, 4, 4, 'S'); c.disc(23, 13, 1.5, 'Y' if f in (1, 2) else 'O')
    c.rect(6, 23, 13, 6, 'n')
    if f >= 4:
        y = min(12 + (f - 4) * 4, 23)
        c.rect(11, y, 3, 4, 'W'); c.rect(11, y, 3, 1, 'Y' if f >= 8 else 'W')


def zm5_lucky_box(c, f):  # a hand reaches into a lucky-draw box and pulls out the winning tile
    c.box(5, 14, 21, 16, 'R'); c.rect(11, 14, 9, 2, 'K')
    c.rect(5, 20, 21, 2, 'Y')
    d = [0, 4, 8, 10, 10, 8, 4, 0, -4, -6][min(f, 9)]
    c.rect(12, 0, 7, 6 + d, 'T')
    if f >= 6:
        t(c, 12, 6 + d, 'b', 8, edge='Y' if f >= 9 else 'K')


def zm6_lottery(c, f):  # lottery balls tumble in a drum; one pops out with the winning number
    c.disc(15, 12, 10, 'C'); c.ring(15, 12, 10, 'W')
    for k in range(6):
        a = f * 0.9 + k * 1.05
        c.disc(round(15 + 6 * math.cos(a)), round(12 + 6 * math.sin(a)), 1.5, ['R', 'Y', 'B', 'G', 'P', 'O'][k])
    c.rect(14, 22, 3, 4, 'S')
    if f >= 6:
        y = min(22 + (f - 6) * 2, 27)
        c.disc(15, y, 2.5, 'Y'); s2.text(c, '8', 14, y - 2, 'K') if False else c.px(15, y, 'K')


def zm7_card_draw(c, f):  # the top card of a deck slides off and flips up: the winning tile
    for k in range(4):
        c.rect(5 + k, 12 + k, 9, 13, 'K'); c.rect(6 + k, 13 + k, 7, 11, 'B')
    u = clamp01((f - 2) / 5)
    x = round(lerp(5, 18, u)); y = round(lerp(12, 8, u))
    if f < 7:
        c.rect(x, y, 9, 13, 'K'); c.rect(x + 1, y + 1, 7, 11, 'B')
    else:
        w = [3, 6, 9][min(f - 7, 2)]
        c.rect(x + (9 - w) // 2, y, w, 13, 'Y' if f >= 11 and f % 2 else 'K'); c.rect(x + (9 - w) // 2 + 1, y + 1, max(w - 2, 0), 11, 'W')
        if w == 9:
            digit(c, 5, x + 4, y + 3, 'K'); c.rect(x + 2, y + 9, 5, 2, 'R')


def zm8_plunger(c, f):  # a pinball plunger is pulled back and fires the tile up the lane
    c.rect(24, 2, 1, 29, 'S'); c.rect(30, 2, 1, 29, 'S')
    pull = [0, 2, 4, 6, 6, 0, 0, 0][min(f, 7)]
    c.rect(26, 25 + pull, 3, 6, 'R'); c.rect(25, 31, 5, 1, 'S')
    y = 18 + pull if f < 5 else max(18 - (f - 5) * 6, -20)
    if y > -10:
        t(c, 24, y, 'd', 3) if False else c.rect(25, y, 5, 7, 'W')
    if f >= 9:
        t(c, 6, 8, 'd', 3, edge='Y' if f % 2 else 'K')
        glint(c, f, (5, 4))


def zm9_fortune_sticks(c, f):  # a cup of fortune sticks is shaken until one stick falls out: the winning one
    tilt = [0, 1, 0, -1][f % 4] if f < 8 else 2
    for k in range(5):
        c.rect(9 + k * 3 + tilt, 4 - (k % 2) * 2, 1, 14, 'T')
    c.rect(8 + tilt, 12, 15, 17, 'R'); c.rect(8 + tilt, 12, 15, 2, 'Y')
    if f >= 8:
        u = clamp01((f - 8) / 3)
        x = round(lerp(20, 24, u)); y = round(lerp(6, 22, u))
        c.line(x, y, x + 2, y + 9, 'Y'); c.px(x + 2, y + 9, 'R')


def zm10_cookie_jar(c, f):  # a hand dips into a jar and comes out with a winning tile instead of a cookie
    c.rect(7, 12, 17, 18, 'C'); c.rect(7, 12, 1, 18, 'W'); c.rect(9, 9, 13, 3, 'o')
    for k in range(4):
        c.disc(11 + k * 3, 25 - (k % 2) * 3, 2, 'T')
    d = [0, 4, 8, 10, 10, 6, 2, -2, -4, -4, -4, -4, -4, -4, -4, -4][f]
    c.rect(13, 0, 5, 6 + d, 'T')
    if f >= 5:
        t(c, 12, 6 + d, 'c', 8, edge='Y' if f >= 8 else 'K')


def zm11_touchscreen(c, f):  # a fingertip touches a phone screen and the winning tile lights up
    c.box(7, 1, 17, 30, 'n', edge='K')
    c.rect(9, 4, 13, 22, 'N')
    t(c, 12, 10, 'd', 9, up=f >= 5, edge='Y' if f >= 5 and f % 2 else 'K')
    if 3 <= f < 9:
        c.ring(15, 15, (f - 2) * 2, 'C')
    c.rect(13, 28, 5, 1, 's')


def zm12_flick(c, f):  # a finger flicks the tile up into the air; it spins and lands face up
    if f < 2:
        t(c, 12, 22, 'd', 7, up=False)
        c.rect(4, 25, 8, 3, 'T')
    else:
        u = clamp01((f - 2) / 8)
        x, y = arc((12, 22), (12, 22), u, 22)
        w = [7, 5, 1, 5][f % 4] if u < 1 else 7
        c.rect(round(x) + (7 - w) // 2, round(y), w, 10, 'K')
        c.rect(round(x) + (7 - w) // 2 + 1, round(y) + 1, max(w - 2, 0), 8, 'W' if f % 4 < 2 or u >= 1 else 'G')
        if u >= 1:
            t(c, 12, 22, 'd', 7, edge='Y' if f % 2 else 'K')
    c.rect(0, 32, 31, 0, 'S')


def zm13_braille(c, f):  # fingertips read the raised dots of a tile and know it is the winner
    c.box(4, 10, 23, 14, 'W')
    for k in range(6):
        c.disc(8 + (k % 3) * 7, 14 + (k // 3) * 6, 1.5, 'w' if k * 2 > f else 'B')
    x = 4 + min(f, 12) * 2
    c.rect(x, 3, 5, 10, 'T'); c.rect(x, 12, 5, 1, 'v')
    if f >= 13:
        glint(c, f, (27, 4))


def zm14_mailbox(c, f):  # a mailbox flag pops up, and inside the box is the winning tile
    c.rect(14, 20, 3, 11, 'o')
    c.rect(4, 8, 23, 12, 'B'); c.disc(4, 14, 6, 'B'); c.rect(4, 8, 1, 12, 'b')
    flag = f >= 3
    c.rect(26, 6 if flag else 14, 2, 8 if flag else 2, 'R'); c.rect(26, 6 if flag else 14, 4, 3, 'R')
    if f >= 6:
        u = clamp01((f - 6) / 4)
        t(c, round(lerp(9, 1, u)), 10, 'c', 4, edge='Y' if f >= 10 else 'K')
    c.rect(0, 9, 3, 11, 'b') if f < 6 else None


def zm15_self_five(c, f):  # self high-five: two hands of the same player clap, and sparks fly
    gap = [12, 9, 5, 2, 0, 0, 2, 5][f % 8] if f < 8 else 0
    c.rect(15 - gap - 7, 8, 7, 14, 'T'); c.rect(15 + gap + 1, 8, 7, 14, 'T')
    for k in range(4):
        c.rect(15 - gap - 7 + k * 2, 4, 1, 4, 'T'); c.rect(15 + gap + 1 + k * 2, 4, 1, 4, 'T')
    if gap == 0:
        c.sparkle(15, 4, 3, 'y'); c.sparkle(15, 24, 2, 'y')
    if f >= 10:
        glint(c, f, (4, 27), (27, 27))


AP = [ap1_ping_pong, ap2_ducklings, ap3_drum, ap4_cards, ap5_copier, ap6_mirror, ap7_clone, ap8_pancakes,
      ap9_triple_jump, ap10_trident, ap11_egg_carton, ap12_trampoline, ap13_gong, ap14_cookie_cutter, ap15_peapod]
MS = [ms1_whisk, ms2_blender, ms3_two_paints, ms4_braid, ms5_cocktail_shaker, ms6_yarn, ms7_marbles, ms8_dj_mixer,
      ms9_zipper, ms10_shuffle, ms11_two_rivers, ms12_salad, ms13_puzzle_halves, ms14_checkerboard, ms15_bubble_tea]
MQ = [mq1_door, mq2_shutters, mq3_snail, mq4_umbrella, mq5_hedgehog, mq6_drawbridge, mq7_shoji, mq8_tent,
      mq9_shop_sign, mq10_clam, mq11_sleep, mq12_garage, mq13_cat_nap, mq14_shield_bubble, mq15_blinds]
HS = [hs1_flip, hs2_seasons, hs3_pot_lift, hs4_pull_flower, hs5_orchid, hs6_chrysanthemum, hs7_wall_end,
      hs8_petals_count, hs9_hopping_tile, hs10_snowflake, hs11_petal_rain, hs12_flower_clock, hs13_bulb,
      hs14_bouquet_toss, hs15_flower_door]
AS = [as1_scissors, as2_bouncer, as3_ruler, as4_number_line, as5_crusts, as6_hedge, as7_bullseye, as8_no_entry,
      as9_piano, as10_goldilocks, as11_elevator, as12_mouse_cheese, as13_lane, as14_eraser, as15_accordion]
PH = [ph1_level, ph2_train, ph3_iron, ph4_rolling_pin, ph5_pulse, ph6_skip_stone, ph7_counting, ph8_hopscotch,
      ph9_metronome, ph10_graph_line, ph11_zen_rake, ph12_paper_plane, ph13_escalator, ph14_bike, ph15_marching]
ZM = [zm1_thumb, zm2_fingerprint, zm3_tap, zm4_vending, zm5_lucky_box, zm6_lottery, zm7_card_draw, zm8_plunger,
      zm9_fortune_sticks, zm10_cookie_jar, zm11_touchscreen, zm12_flick, zm13_braille, zm14_mailbox, zm15_self_five]
SHEETS = {'allpungs': AP, 'mixedsuit': MS, 'menqing': MQ, 'huashang': HS, 'allsimples': AS, 'pinghu': PH,
          'zimo': ZM}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fns in SHEETS.items():
        s2.sheet(fns, 16, f'{out}/{name}.png')
    del big, face, trio
