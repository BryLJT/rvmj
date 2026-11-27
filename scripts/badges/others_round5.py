"""15 more options each for Ping Hu and Zi Mo (Bryan, 2026-11-27), numbered 24-38 after the earlier 1-23.
Every idea is new; none repeats an earlier option.
Run:  python3 -I tools/others_round5.py <out_dir>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import t, digit, ground, glint, lerp, arc, clamp01, tri  # noqa: E402

X3 = [5, 12, 19]
X4 = [2, 9, 16, 23]


# ======================= PING HU 平胡 =======================
def pa24_cradle(c, f):  # a Newton's cradle swings steadily: click, click, an even, plain rhythm
    c.rect(3, 3, 25, 2, 'S'); c.rect(3, 28, 25, 2, 'S')
    a = math.sin(f * math.pi / 4)
    for k in range(5):
        bx = 7 + k * 4
        ang = 0
        if k == 0 and a < 0:
            ang = a * 0.6
        if k == 4 and a > 0:
            ang = a * 0.6
        x = bx + 16 * math.sin(ang)
        y = 5 + 16 * math.cos(ang)
        c.line(bx, 5, round(x), round(y), 's')
        c.disc(round(x), round(y) + 2, 2, 'S'); c.px(round(x) - 1, round(y) + 1, 'W')


def pa25_slinky(c, f):  # a spring toy walks down three steps, one, two, three, in a smooth run
    for k in range(3):
        x, y = 1 + k * 9, 10 + k * 7
        c.rect(x, y, 30 - x, 31 - y, ['t', 'o', 'T'][k]); c.rect(x, y, 30 - x, 1, 'v'); c.rect(x, y, 1, 31 - y, 'K')
    step = min(f // 5, 2)
    u = (f % 5) / 4 if f < 15 else 0
    x0, y0 = 4 + step * 9, 9 + step * 7
    x1, y1 = x0 + 9, y0 + 7
    for k in range(6):
        v = k / 5
        if u < 0.5:
            x, y = arc((x0, y0), (x0 + 4, y0 - 2), v, 3 + u * 10)
        else:
            x, y = arc((x0 + 4 * (u - 0.5) * 2, y0), (x1, y1), v, 8)
        c.disc(round(x), round(y) - 2, 2, ['R', 'O', 'Y', 'L', 'C', 'P'][k])


def pa26_pen_writes(c, f):  # a fountain pen writes 1 2 3 in a neat line across the page
    c.rect(1, 8, 29, 16, 'v'); c.rect(1, 20, 29, 1, 'w')
    n = min(f // 4 + 1, 3)
    for k in range(n):
        digit(c, k + 1, 7 + k * 8, 13, 'b', 1)
    x = 7 + (n - 1) * 8 + 3
    if f < 12:
        c.line(x, 17, x + 7, 5, 'K'); c.line(x + 1, 17, x + 8, 5, 'n'); c.px(x, 18, 'Y')
    else:
        glint(c, f, (27, 4))


def pa27_unfold(c, f):  # a crumpled sheet unfolds and smooths out perfectly flat
    u = clamp01(f / 9)
    w = round(lerp(8, 27, u)); h = round(lerp(10, 18, u))
    x, y = 15 - w // 2, 15 - h // 2
    c.rect(x, y, w, h, 'W')
    if u < 1:
        for k in range(4):
            c.line(x + k * w // 4, y, x + (k + 1) * w // 4, y + h - 1, 'w')
    else:
        for k in range(3):
            c.rect(x + 3, y + 4 + k * 4, w - 6, 1, 'C')
    if f >= 12:
        glint(c, f, (28, 4))


def pa28_rack_runs(c, f):  # a rack of tiles lights up in runs: 1 2 3, then 4 5 6, then 7 8 9
    c.rect(0, 22, 31, 3, 'o'); c.rect(0, 25, 31, 1, 't')
    run = min(f // 4, 2)
    for k in range(4):
        n = run * 3 + k + 1 if k < 3 else 0
        if k < 3:
            t(c, 3 + k * 9, 11, 'b', n, edge='Y' if f % 4 >= 2 else 'K')
    for k in range(3):
        c.rect(3 + k * 9 + 2, 27, 3, 2, 'Y' if k <= run else 's')


def pa29_milestones(c, f):  # a car drives along a flat road past milestones 1, 2, 3
    c.rect(0, 24, 31, 8, 's'); c.rect(0, 27, 31, 1, 'W')
    for k in range(3):
        x = (8 + k * 12 - f * 2) % 40 - 4
        c.rect(x, 14, 5, 9, 'W'); c.rect(x, 14, 5, 2, 'R'); digit(c, (f // 6 + k) % 9 + 1, x + 2, 16, 'K')
    c.rect(9, 18, 12, 5, 'B'); c.rect(12, 15, 7, 3, 'C'); c.disc(12, 23, 1.6, 'K'); c.disc(19, 23, 1.6, 'K')


def pa30_typewriter(c, f):  # a typewriter types 1 2 3, key after key, in a straight line
    c.rect(4, 4, 23, 10, 'W'); c.rect(4, 4, 23, 1, 'w')
    n = min(f // 3 + 1, 3) if f < 12 else 3
    for k in range(n):
        digit(c, k + 1, 9 + k * 6, 7, 'K')
    c.rect(2, 14, 27, 12, 'K'); c.rect(3, 15, 25, 2, 'S')
    for r in range(2):
        for k in range(6):
            down = (f % 3 == 0 and k == (f // 3) % 6 and r == 0)
            c.rect(4 + k * 4, 19 + r * 4 + (1 if down else 0), 3, 2, 'v')
    c.rect(1, 26, 29, 3, 'S')


def pa31_ring_stacker(c, f):  # a baby's ring stacker: rings go on in order, biggest to smallest
    c.rect(14, 6, 3, 21, 'o'); c.rect(6, 27, 19, 3, 'o')
    cols = ['R', 'O', 'Y', 'G', 'B']
    for k in range(min(f // 2 + 1, 5)):
        w = 17 - k * 3
        y = 23 - k * 4
        c.rect(15 - w // 2, y, w, 4, cols[k]); c.rect(15 - w // 2, y, w, 1, 'W')
    if f >= 10:
        c.disc(15, 4, 2, 'P')


def pa32_paper_dolls(c, f):  # a strip of paper dolls unfolds: identical figures holding hands in a row
    n = min(f // 2 + 1, 5)
    for k in range(n):
        x = 1 + k * 6
        c.disc(x + 3, 10, 2, 'W'); c.rect(x + 1, 13, 5, 7, 'W'); c.rect(x, 14, 7, 2, 'W')
        c.rect(x + 1, 20, 2, 6, 'W'); c.rect(x + 4, 20, 2, 6, 'W')
    if f >= 11:
        glint(c, f, (28, 4))


def pa33_curling(c, f):  # a curling stone slides dead straight down the ice to the centre of the house
    c.rect(0, 0, 31, 32, 'C')
    c.ring(15, 6, 5, 'R'); c.ring(15, 6, 3, 'W'); c.disc(15, 6, 1.5, 'B')
    y = round(lerp(28, 6, clamp01(f / 10)))
    c.disc(15, y, 3, 'S'); c.rect(14, y - 4, 3, 2, 'R'); c.px(13, y - 1, 'W')
    if f >= 11:
        glint(c, f, (26, 14))


def pa34_toast(c, f):  # a toaster pops up two slices of plain toast
    c.rect(6, 16, 19, 12, 'S'); c.rect(6, 16, 19, 1, 'W'); c.rect(25, 20, 2, 2, 'K')
    up = [0, 0, 0, 0, 6, 9, 10, 9, 9, 9, 9, 9, 9, 9, 9, 9][f]
    for x in (9, 16):
        c.rect(x, 16 - up, 6, 8, 'T'); c.rect(x + 1, 17 - up, 4, 6, 'v')
    c.rect(6, 16, 19, 1, 'W')
    if f in (4, 5):
        c.px(12, 3, 'y'); c.px(19, 4, 'y')


def pa35_sheep(c, f):  # sheep jump a fence one after another, one, two, three, steady as counting to sleep
    ground(c, 27, 'g', 'G')
    c.rect(14, 19, 1, 8, 'o'); c.rect(18, 19, 1, 8, 'o'); c.rect(13, 21, 7, 1, 'o'); c.rect(13, 24, 7, 1, 'o')
    for k in range(3):
        u = ((f - k * 5) % 15) / 7
        if 0 <= u <= 1:
            x, y = arc((4, 24), (26, 24), u, 14)
            c.disc(round(x), round(y) - 2, 3, 'W'); c.rect(round(x) + 2, round(y) - 4, 2, 2, 'K')
    digit(c, min(f // 5 + 1, 3), 26, 2, 'y')


def pa36_rice_bowl(c, f):  # a bowl of plain white rice, steam rising gently
    c.disc(15, 19, 6, 'W'); c.disc(12, 20, 4, 'W'); c.disc(18, 20, 4, 'W')
    for k in range(4):
        c.px(11 + k * 3, 17 + (k % 2), 'v')
    for j in range(9):
        w = 25 - j * 2
        c.rect(15 - w // 2, 21 + j, w, 1, 'B' if j in (2, 3) else ('C' if j == 0 else 'b'))
    c.rect(10, 30, 11, 1, 'b')
    for k in range(3):
        y = 11 - ((f + k * 3) % 8)
        c.px(11 + k * 4 + (1 if (f + k) % 4 < 2 else 0), y, 'w')


def pa37_cairn(c, f):  # flat stones are stacked one on another into a calm, balanced pile
    ground(c, 28, 'y', 'O')
    sizes = [(21, 4), (17, 4), (13, 3), (9, 3), (5, 2)]
    y = 28
    for k, (w, h) in enumerate(sizes[:min(f // 2 + 1, 5)]):
        y -= h
        c.rect(15 - w // 2, y, w, h, 'S' if k % 2 else 's'); c.rect(15 - w // 2, y, w, 1, 'W')
    if f >= 10:
        glint(c, f, (26, 6))


def pa38_grid_runs(c, f):  # tiles slide into a 3x3 grid as three neat runs: 1 2 3, 4 5 6, 7 8 9
    for k in range(9):
        r, col = k // 3, k % 3
        if f < k:
            continue
        x = 3 + col * 9
        dy = 0 if f >= k + 1 else -3
        c.rect(x, 2 + r * 10 + dy, 7, 9, 'K'); c.rect(x + 1, 3 + r * 10 + dy, 5, 7, 'W')
        digit(c, k + 1, x + 3, 4 + r * 10 + dy, 'Y' if f >= 12 and f % 2 else 'K')


# ======================= ZI MO 自摸 =======================
ZM_TILES = {'dot 8 (now)': ('d', 8), '中 red dragon': ('Z', 0), '發 green dragon': ('F', 0), '1 dot': ('d', 1),
            'East wind': ('E', 0), '9 characters': ('c', 9), '2 bamboo': ('b', 2)}


def _plain_tile(c, x, y, w, h, edge):
    c.rect(x, y, w, h, edge)
    c.rect(x + 1, y + 1, w - 2, h - 2, 'W')
    c.rect(x + 1, y + h - 2, w - 2, 1, 'G')


def _stick(c, x, y, h, col, end, w=2, joint=None):
    """A plain straight stick: a rod w px wide and h tall. Its end rows are a darker shade at the SAME width
    (no caps sticking out, so it never reads as the letter I). joint: an optional row index drawn darker."""
    c.rect(x, y, w, h, col)
    c.rect(x, y, w, 1, end)
    c.rect(x, y + h - 1, w, 1, end)
    if joint is not None:
        c.rect(x, y + joint, w, 1, end)


def bam2_A(c, x, y, edge='K'):  # two straight sticks side by side
    _plain_tile(c, x, y, 9, 14, edge)
    _stick(c, x + 2, y + 2, 9, 'G', 'g', joint=4)
    _stick(c, x + 5, y + 2, 9, 'G', 'g', joint=4)


def bam2_B(c, x, y, edge='K'):  # a blue straight stick above a green one, as on many real sets
    _plain_tile(c, x, y, 9, 14, edge)
    _stick(c, x + 3, y + 2, 4, 'B', 'b', w=3)
    _stick(c, x + 3, y + 7, 4, 'G', 'g', w=3)


def bam2_C(c, x, y, edge='K'):  # two straight green sticks stacked, a gap between them
    _plain_tile(c, x, y, 9, 14, edge)
    _stick(c, x + 3, y + 2, 4, 'G', 'g', w=3)
    _stick(c, x + 3, y + 7, 4, 'G', 'g', w=3)


def bam2_D(c, x, y, edge='K'):  # two thin straight sticks stacked, with a clear gap
    _plain_tile(c, x, y, 9, 14, edge)
    _stick(c, x + 4, y + 2, 4, 'G', 'g', w=1)
    _stick(c, x + 4, y + 7, 4, 'G', 'g', w=1)


def bam2_E(c, x, y, edge='K'):  # the small standard tile used on the other badges (7x10), two straight sticks stacked
    _plain_tile(c, x + 1, y + 2, 7, 10, edge)
    _stick(c, x + 3, y + 3, 3, 'G', 'g', w=3)
    _stick(c, x + 3, y + 7, 3, 'G', 'g', w=3)


TWO_BAMBOO = {'A': bam2_A, 'B': bam2_B, 'C': bam2_C, 'D': bam2_D, 'E': bam2_E}


def two_bamboo(c, x, y, edge='K', style='D'):
    TWO_BAMBOO[style](c, x, y, edge)


def zx24_wall_slam(c, f, tile_face='2 bamboo', style='D'):  # APPROVED: a hand draws a tile from the wall and slaps it down face up: "zi mo!"
    """Timing (fixed after Bryan said the glimmer looked oddly timed): draw f0-5, slap and bounce f6-8 with dust,
    then the gold edge comes on at f9 and pulses every 2 frames, one shine sweeps the face f10-12, a sparkle twinkles f12-15."""
    for k in range(7):
        c.rect(1 + k * 4, 2, 4, 6, 'K'); c.rect(2 + k * 4, 3, 2, 4, 'G')
    if f < 6:
        u = clamp01(f / 5)
        y = round(lerp(4, 16, u))
        t(c, 21, y, up=False)
        c.rect(19, y - 3, 11, 4, 'T')
        return
    y = 17 if f != 6 else 16
    edge = 'K' if f < 9 else ('Y' if (f - 9) // 2 % 2 == 0 else 'O')
    su, n = ZM_TILES[tile_face]
    if tile_face == '2 bamboo':
        y -= 3
        two_bamboo(c, 11, y, edge=edge, style=style)
    elif n:
        t(c, 12, y, su, n, edge=edge)
    else:
        from kit import htile
        htile(c, 12, y, 7, 10, su, edge=edge)
    if f == 6:
        c.rect(10, y - 4, 11, 4, 'T')
    if f in (6, 7):
        for d in (-3, 9):
            c.px(12 + d + (f - 6) * (1 if d > 0 else -1), 26, 's'); c.px(12 + d, 25, 'w')
    if 10 <= f <= 12:
        sx = 12 + (f - 10) * 3
        for k in range(3):
            if c.p.get((sx + k, y + 2 + k * 2)) in ('W',):
                c.px(sx + k, y + 2 + k * 2, 'y')
            if c.p.get((sx + k, y + 3 + k * 2)) in ('W',):
                c.px(sx + k, y + 3 + k * 2, 'y')
    if f >= 12:
        c.sparkle(24, 10, 1 if (f - 12) // 2 == 0 else 2)


def zx25_eight_ball(c, f):  # shake a magic 8-ball yourself; the answer floats up: the winning tile
    sh = [0, 2, 0, -2][f % 4] if f < 6 else 0
    c.disc(15 + sh, 16, 12, 'K'); c.disc(11 + sh, 11, 2, 'n')
    c.disc(15 + sh, 17, 6, 'b')
    if f >= 7:
        tri(c, [(15, 13), (11, 20), (19, 20)], 'B')
        t(c, 12, 12, 'd', 8, edge='C' if f % 2 else 'b')


def zx26_boomerang(c, f):  # throw a boomerang; it curves round and comes back to your own hand with the tile
    c.rect(1, 22, 6, 4, 'T')
    a = f / 12 * 2 * math.pi
    if f < 12:
        x, y = 15 + 11 * math.sin(a), 15 - 9 * math.sin(a * 0.5) - 3
        x = 6 + 10 * (1 - math.cos(a))
        y = 20 - 14 * math.sin(a / 2)
        ang = f * 1.2
        c.line(round(x - 3 * math.cos(ang)), round(y - 3 * math.sin(ang)), round(x), round(y), 'o')
        c.line(round(x), round(y), round(x + 3 * math.sin(ang)), round(y - 3 * math.cos(ang)), 'o')
        if f >= 6:
            t(c, round(x) - 3, round(y) + 2, 'c', 2)
    else:
        t(c, 2, 11, 'c', 2, edge='Y' if f % 2 else 'K')


def zx27_yoyo(c, f):  # a yo-yo drops on its string and comes back up into your hand holding the tile
    c.rect(12, 0, 7, 4, 'T')
    d = [2, 6, 11, 15, 18, 18, 15, 11, 6, 2, 0, 0, 0, 0, 0, 0][f]
    c.rect(15, 4, 1, d, 'W')
    c.disc(15, 6 + d, 3, 'R'); c.px(15, 6 + d, 'W')
    if f >= 5:
        t(c, 12, 10 + d, 'b', 9, edge='Y' if f >= 10 and f % 2 else 'K')


def zx28_cuckoo(c, f):  # a cuckoo clock strikes; the little door opens and out pops the winning tile
    tri(c, [(15, 1), (3, 9), (27, 9)], 't')
    c.rect(5, 9, 21, 20, 'o'); c.disc(15, 22, 4, 'v'); c.line(15, 22, 15, 19, 'K'); c.line(15, 22, 17, 22, 'K')
    open_ = f >= 4
    c.rect(12, 11, 7, 6, 'n' if open_ else 't')
    if open_:
        out = min(f - 4, 3)
        t(c, 12 + 0, 9 - out, 'd', 4, edge='Y' if f % 2 else 'K')
    c.rect(9, 29, 1, 3, 'Y'); c.rect(21, 29, 1, 3, 'Y')


def zx29_prize_wheel(c, f):  # spin a prize wheel yourself; it slows and the pointer lands on the winning slice
    spin = [0, 60, 115, 160, 200, 230, 255, 272, 284, 290, 292, 292, 292, 292, 292, 292][f]
    for k in range(8):
        a0 = math.radians(spin + k * 45)
        for r in range(1, 12):
            for da in range(0, 45, 6):
                a = a0 + math.radians(da)
                c.px(round(15 + r * math.cos(a)), round(17 + r * math.sin(a)), ['R', 'Y', 'B', 'G'][k % 4] if k != 2 else 'W')
    c.ring(15, 17, 12, 'K'); c.disc(15, 17, 1.5, 'Y')
    tri(c, [(13, 1), (17, 1), (15, 5)], 'K')
    if f >= 10:
        glint(c, f, (27, 3))


def zx30_party_popper(c, f):  # pull the string on a party popper yourself: bang, confetti, and the tile flies out
    tri(c, [(4, 28), (10, 20), (12, 26)], 'P')
    pulled = f >= 4
    c.line(4, 28, 2 if pulled else 4, 31, 'W')
    if pulled:
        r = min(f - 4, 8)
        for k in range(8):
            a = -1.6 + k * 0.3
            c.px(round(11 + r * 2 * math.cos(a)), round(23 + r * 2 * math.sin(a)), ['R', 'Y', 'C', 'L'][k % 4])
        u = clamp01((f - 4) / 5)
        t(c, round(lerp(9, 18, u)), round(lerp(18, 4, u)), 'c', 5, edge='Y' if f >= 10 and f % 2 else 'K')


def zx31_sword_stone(c, f):  # a hand pulls a sword from the stone, and the winning tile comes up on the hilt
    c.disc(15, 27, 9, 'S'); c.rect(6, 27, 19, 5, 'S'); c.disc(12, 24, 2, 's')
    up = round(lerp(0, 10, clamp01((f - 2) / 7)))
    c.rect(15, 14 - up, 1, 13, 'W'); c.rect(12, 13 - up, 7, 1, 'Y')
    t(c, 12, 2 - up + 1 if up < 8 else -4, 'c', 6) if False else None
    c.rect(13, 9 - up, 5, 4, 'T')
    if f >= 9:
        t(c, 20, 2, 'c', 6, edge='Y' if f % 2 else 'K')
        glint(c, f, (5, 6))


def zx32_drawer(c, f):  # pull open a drawer yourself; the winning tile is sitting inside
    c.rect(3, 4, 25, 25, 'o'); c.rect(5, 6, 21, 9, 't'); c.rect(14, 10, 3, 1, 'Y')
    out = round(lerp(0, 6, clamp01((f - 2) / 5)))
    c.rect(5 - 0, 17 + out, 21, 9, 'T'); c.rect(13, 21 + out, 5, 1, 'Y')
    c.rect(5, 17 + out, 21, 1, 'o')
    if f >= 7:
        t(c, 12, 11 + out - 1, 'b', 2, edge='Y' if f >= 10 and f % 2 else 'K')
        c.rect(5, 18 + out, 21, 8, 'T'); c.rect(13, 21 + out, 5, 1, 'Y')


def zx33_match(c, f):  # strike a match yourself; the flame lights up the winning tile in the dark
    c.rect(0, 0, 31, 32, 'n')
    x = round(lerp(4, 8, clamp01(f / 3)))
    c.line(x, 28, x + 6, 18, 'T')
    lit = f >= 3
    if lit:
        fl = [3, 4, 3, 2][f % 4]
        c.rect(x + 6, 18 - fl, 2, fl, 'O'); c.px(x + 6, 17, 'y')
        t(c, 17, 9, 'd', 3, edge='Y' if f >= 6 and f % 2 else 'K')
    else:
        c.rect(x + 6, 17, 2, 2, 'R')


def zx34_light_switch(c, f):  # flick the light switch yourself; the room lights up and shows the winning tile
    on = f >= 4
    c.rect(0, 0, 31, 32, 'y' if on else 'n')
    c.rect(3, 10, 6, 10, 'W' if on else 's'); c.rect(5, 12 + (0 if on else 4), 2, 4, 'S')
    c.rect(9, 14 + (0 if on else 2), 5, 3, 'T')
    if on:
        t(c, 18, 11, 'c', 7, edge='Y' if f >= 8 and f % 2 else 'K')
        c.disc(22, 3, 2, 'W')


def zx35_pick_fruit(c, f):  # reach up and pick a tile off a tree like a ripe fruit
    c.rect(14, 18, 3, 14, 't'); c.disc(15, 10, 10, 'G'); c.disc(9, 13, 5, 'g'); c.disc(22, 12, 5, 'g')
    for (x, y) in ((8, 8), (22, 7)):
        c.disc(x, y, 1.5, 'R')
    pick = round(lerp(0, 12, clamp01((f - 5) / 6)))
    t(c, 14, 8 + pick, 'd', 6, edge='Y' if f >= 11 and f % 2 else 'K')
    hy = round(lerp(31, 18 + pick, clamp01(f / 5)))
    c.rect(16, hy, 5, 6, 'T')


def zx36_music_box(c, f):  # turn the crank of a music box yourself; the lid opens and the winning tile spins up
    c.rect(5, 18, 21, 11, 'R'); c.rect(5, 18, 21, 1, 'Y'); c.rect(5, 28, 21, 1, 'r')
    a = f * math.pi / 4
    c.line(26, 23, 26 + round(3 * math.cos(a)), 23 + round(3 * math.sin(a)), 'Y')
    lid = clamp01((f - 4) / 3)
    c.rect(5, 18 - round(10 * lid), 21, 2, 'R') if lid < 1 else c.rect(3, 6, 2, 12, 'R')
    if lid >= 1:
        w = [7, 5, 1, 5][f % 4]
        c.rect(15 - w // 2, 7, w, 10, 'K'); c.rect(15 - w // 2 + 1, 8, max(w - 2, 0), 8, 'W')
        if w == 7:
            t(c, 12, 7, 'd', 5)
        c.rect(15, 17, 1, 1, 'S')
    for k in range(2):
        c.px(20 + k * 3, 5 - (f + k) % 4, 'C')


def zx37_paint_tile(c, f):  # paint your own winning tile onto a canvas, stroke by stroke
    c.rect(6, 4, 19, 22, 'W'); c.rect(6, 4, 19, 1, 'w'); c.line(4, 31, 9, 26, 'o'); c.line(26, 31, 21, 26, 'o')
    n = min(f, 10)
    order = [(10, 8, 11, 1), (10, 8, 1, 16), (20, 8, 1, 16), (10, 23, 11, 1), (11, 20, 9, 2), (13, 11, 2, 2),
             (16, 11, 2, 2), (13, 15, 2, 2), (16, 15, 2, 2), (12, 9, 7, 1)]
    cols = ['K', 'K', 'K', 'K', 'G', 'B', 'B', 'B', 'B', 'W']
    for k in range(n):
        x, y, w, h = order[k]
        c.rect(x, y, w, h, cols[k])
    if f < 10:
        x, y, w, h = order[n - 1] if n else order[0]
        c.line(x + w, y + h, x + w + 6, y + h - 7, 'o'); c.px(x + w, y + h, 'R')
    else:
        glint(c, f, (28, 3))


def zx38_red_button(c, f):  # press the big red button yourself, and the winning tile pops up
    c.rect(6, 22, 19, 8, 'S'); c.rect(6, 22, 19, 1, 'W')
    press = f in (3, 4)
    c.rect(10, 18 + (2 if press else 0), 11, 4 - (2 if press else 0), 'R'); c.rect(10, 18 + (2 if press else 0), 11, 1, 'P')
    hy = 13 if not press else 15
    if f <= 5:
        c.rect(13, hy - 6, 5, 6, 'T')
    if f >= 5:
        y = round(lerp(18, 3, clamp01((f - 5) / 3)))
        t(c, 12, y, 'b', 3, edge='Y' if f >= 9 and f % 2 else 'K')


PING15 = [pa24_cradle, pa25_slinky, pa26_pen_writes, pa27_unfold, pa28_rack_runs, pa29_milestones, pa30_typewriter,
          pa31_ring_stacker, pa32_paper_dolls, pa33_curling, pa34_toast, pa35_sheep, pa36_rice_bowl, pa37_cairn,
          pa38_grid_runs]
ZIMO15 = [zx24_wall_slam, zx25_eight_ball, zx26_boomerang, zx27_yoyo, zx28_cuckoo, zx29_prize_wheel, zx30_party_popper,
          zx31_sword_stone, zx32_drawer, zx33_match, zx34_light_switch, zx35_pick_fruit, zx36_music_box,
          zx37_paint_tile, zx38_red_button]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(PING15, 16, f'{out}/pinghu_r5.png')
    s2.sheet(ZIMO15, 16, f'{out}/zimo_r5.png')
