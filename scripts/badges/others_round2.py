"""Round 2 for three non-legendary hands (Bryan, 2026-11-27):
- Small Three Dragons: 15 variations on the baby dragon (round 1 option 5).
- Pure Suit: the 15 round 1 options redone with green as the one colour.
- Last Tile Catch: 15 variations on a fishing rod and a crescent moon.
Run:  python3 -I tools/others_round2.py <out_dir>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
import others_rare as R  # noqa: E402
from kit import t, water, glint, lerp, arc, clamp01, tri  # noqa: E402

XIAO, SAN, YUAN = R.XIAO, R.SAN, R.YUAN


# ---------------- the baby dragon ----------------
def baby(c, x, y, f=0, col='L', mouth_open=False, eyes=True, face_right=True):
    """A chibi dragon about 13x14. (x, y) is the top-left of its body box."""
    d = 1 if face_right else -1
    hx = x + (8 if face_right else -1)
    c.rect(x, y + 5, 9, 8, col)                      # body
    c.rect(x + 2, y + 7, 5, 5, 'y')                  # belly
    c.rect(hx, y, 6, 6, col)                         # head
    c.px(hx + (1 if face_right else 4), y - 1, 'Y'); c.px(hx + (4 if face_right else 1), y - 1, 'Y')   # horns
    if eyes:
        c.px(hx + (3 if face_right else 2), y + 2, 'K')
    if mouth_open:
        c.rect(hx + (5 if face_right else -1), y + 3, 1, 2, 'R')
    c.rect(x + 1, y + 13, 2, 2, col); c.rect(x + 6, y + 13, 2, 2, col)   # feet
    tx = x - 3 if face_right else x + 9
    c.rect(tx, y + 9, 3, 2, col); c.px(tx + (0 if face_right else 2), y + 8, col)   # tail
    del d


THREE = (('R', 1.0), ('G', 1.0), ('W', 0.6))     # red, green, then a small white: two pungs and a pair


def sd1_rings(c, f):  # the round 1 pick: the baby dragon puffs three smoke rings, red, green, then a small white
    baby(c, 2, 14, mouth_open=f % 4 == 0)
    for i, (col, s) in enumerate(THREE):
        u = f - 4 * i
        if u < 0:
            continue
        c.ring(round(17 + min(u, 6) * 1.5), round(15 - min(u, 6) * 2), max(1.5, 3 * s), col)


def sd2_flames(c, f):  # the baby dragon breathes three little flames: red, green, then a tiny white one
    baby(c, 1, 14, mouth_open=f % 4 < 2)
    i = min(f // 5, 2)
    col, s = THREE[i]
    ln = [2, 5, 8, 9, 6][f % 5]
    for k in range(round(ln * s)):
        w = 1 + k // 3
        c.rect(15 + k, 17 - w // 2 + (k % 2), 1, w, col)
    for j in range(i):
        c.rect(22 + j * 4, 4, 3, 3, THREE[j][0])
    if f >= 15:
        c.rect(30, 5, 1, 1, 'W')


def sd3_hatch(c, f):  # an egg rocks, cracks, and the baby dragon pops out and puffs three puffs
    if f < 6:
        sh = [0, 1, 0, -1][f % 4]
        c.disc(15 + sh, 20, 7, 'v')
        c.disc(15 + sh, 16, 5, 'v')
        if f >= 3:
            c.line(10 + sh, 16, 13 + sh, 18, 'K'); c.line(13 + sh, 18, 16 + sh, 15, 'K'); c.line(16 + sh, 15, 20 + sh, 18, 'K')
    else:
        c.rect(8, 22, 15, 6, 'v'); c.line(8, 22, 11, 20, 'v'); c.line(22, 22, 19, 20, 'v')
        baby(c, 9, 9, mouth_open=True)
        for i, (col, s) in enumerate(THREE):
            if f >= 8 + i * 2:
                c.disc(25, 12 - i * 4, 2 * s, col)


def sd4_nose_balls(c, f):  # the baby dragon balances three balls on its nose: red, green, and a little white on top
    baby(c, 4, 15)
    sway = [0, 1, 0, -1][f % 4]
    stack = min(f // 3 + 1, 3)
    y = 13
    for i in range(stack):
        col, s = THREE[i]
        r = 2.5 * s
        y -= round(r * 2) + 0
        c.disc(17 + sway * (i + 1) // 2, y + round(r), r, col)


def sd5_snore(c, f):  # the baby dragon naps; it snores bubbles: red, green, then a small white one
    c.rect(0, 29, 31, 2, 'g')
    baby(c, 3, 14, eyes=False)
    c.rect(14, 16, 2, 1, 'K')
    i = min(f // 5, 2)
    col, s = THREE[i]
    r = [0.5, 1.5, 2.5, 3.5, 4][f % 5] * s
    c.ring(20, 12, max(r, 1), col)
    c.rect(24, 3 - (f % 3), 3, 1, 'C'); c.line(26, 3 - (f % 3), 24, 5 - (f % 3), 'C'); c.rect(24, 5 - (f % 3), 3, 1, 'C')


def sd6_bubble_wand(c, f):  # the baby dragon blows through a bubble wand: a red, a green and a small white bubble float off
    baby(c, 1, 14)
    c.line(14, 20, 18, 16, 'o'); c.ring(19, 15, 2, 'S')
    for i, (col, s) in enumerate(THREE):
        u = f - 3 - 4 * i
        if u < 0:
            continue
        c.ring(round(20 + u * 1.2), round(13 - u * 1.5), max(1.5, 3 * s), col)


def sd7_sneeze(c, f):  # the baby dragon sniffs, sniffs, and sneezes out three sparks: red, green and a tiny white
    big_sn = f >= 6
    baby(c, 2, 14 - (1 if f in (4, 5) else 0), mouth_open=big_sn)
    if big_sn:
        for i, (col, s) in enumerate(THREE):
            r = min(f - 6, 6)
            x, y = 18 + r * 2, 16 - i * 5 + (i - 1) * r // 2
            c.sparkle(x, y, max(1, round(2 * s)), col)
    else:
        c.px(15, 13 - (f % 2), 'C')


def sd8_tile_hug(c, f):  # the baby dragon hugs its hoard: a 中 tile, a 發 tile and a small 白
    t(c, 2, 18, 'Z'); t(c, 22, 18, 'F')
    c.box(13, 23, 5, 6, 'W', edge='B') if f >= 3 else None
    bob = [0, 0, 1, 1][f % 4]
    baby(c, 9, 7 + bob)
    if f >= 10:
        glint(c, f, (27, 5), (3, 5))


def sd9_candles(c, f):  # a birthday cake with red and green candles and a little white one; the baby dragon blows them out
    c.rect(10, 22, 20, 8, 'P'); c.rect(10, 22, 20, 2, 'W')
    for i, (x, col, h) in enumerate(((13, 'R', 6), (19, 'G', 6), (25, 'W', 3))):
        c.rect(x, 22 - h, 2, h, col)
        if f < 6 + i * 3:
            c.rect(x, 19 - h, 2, 3, 'O' if f % 2 else 'y')
        else:
            c.px(x + (f % 2), 18 - h - (f - 6 - i * 3) % 3, 'w')
    baby(c, 0, 13, mouth_open=6 <= f < 13)


def sd10_spell_name(c, f):  # each puff the baby dragon blows turns into a character: 小, 三, 元
    baby(c, 1, 17, mouth_open=f % 5 < 2)
    for i, g in enumerate((XIAO, SAN, YUAN)):
        if f >= 2 + i * 4:
            s2.glyph(c, g, 1 + i * 10, 1, ('R', 'G', 'W')[i])


def sd11_tail_chase(c, f):  # APPROVED: the baby dragon chases its own tail round in a circle, leaving a red, green and small white trail
    a = f * math.pi / 4
    x, y = 15 + 6 * math.cos(a), 16 + 3 * math.sin(a)
    for i, (col, s) in enumerate(THREE):
        b = a - 1.1 - i * 0.55
        px, py = round(15 + 11 * math.cos(b)), round(17 + 9 * math.sin(b))
        size = 2 if s == 1 else 1
        c.rect(px, py, size, size, col)
    baby(c, round(x) - 6, round(y) - 6, face_right=math.sin(a) < 0)


def sd12_roar(c, f):  # the baby dragon gives a tiny roar and three tiles pop up: 中, 發, then a small 白
    baby(c, 1, 15, mouth_open=f % 4 < 2)
    for i, code in enumerate(('Z', 'F')):
        if f >= 3 + i * 4:
            t(c, 15 + i * 8, 3 + (1 if f == 3 + i * 4 else 0), code)
    if f >= 11:
        c.box(17, 16, 5, 6, 'W', edge='B'); c.rect(18, 17, 3, 4, 'B'); c.rect(19, 18, 1, 2, 'W')


def sd13_portrait(c, f):  # the baby dragon faces you; three scales on its tummy light up red, green and white
    c.rect(8, 12, 15, 15, 'L'); c.rect(9, 3, 13, 10, 'L')
    c.px(10, 2, 'Y'); c.px(20, 2, 'Y'); c.px(10, 1, 'Y'); c.px(20, 1, 'Y')
    blink = f % 8 == 7
    for ex in (12, 18):
        c.rect(ex, 6, 2, 1 if blink else 2, 'K')
    c.rect(14, 10, 3, 1, 'R')
    c.rect(11, 14, 9, 11, 'y')
    for i, (col, s) in enumerate(THREE):
        on = f >= 2 + i * 3
        c.rect(13 + (1 if s < 1 else 0), 15 + i * 3, 5 - (2 if s < 1 else 0), 2, col if on else 'o')
    c.rect(9, 27, 4, 3, 'L'); c.rect(18, 27, 4, 3, 'L')


def sd14_teacup(c, f):  # the baby dragon peeks out of a teacup and puffs steam: red, green, then a wisp of white
    c.rect(5, 18, 19, 10, 'W'); c.rect(24, 20, 3, 5, 'W'); c.rect(3, 28, 23, 2, 'w')
    up = min(f, 4)
    c.rect(10, 18 - up * 2, 9, 2 + up * 2, 'L')
    c.px(12, 19 - up * 2, 'K'); c.px(16, 19 - up * 2, 'K')
    c.px(11, 17 - up * 2, 'Y'); c.px(17, 17 - up * 2, 'Y')
    c.rect(5, 18, 19, 1, 'W')
    for i, (col, s) in enumerate(THREE):
        u = f - 5 - i * 3
        if u >= 0:
            c.disc(14 + i * 3 - 3, 8 - min(u, 4) * 2, max(1, 2 * s), col)


def sd15_footprints(c, f):  # the baby dragon walks across, leaving footprints: red, green, then small white ones
    x = round(lerp(-6, 18, clamp01(f / 10)))
    for k in range(min(f // 2, 6)):
        col, s = THREE[min(k // 2, 2)]
        fx = 1 + k * 4
        c.rect(fx, 27 if k % 2 else 29, 2 if s == 1 else 1, 2 if s == 1 else 1, col)
    baby(c, x, 11 + (f % 2))
    if f >= 11:
        glint(c, f, (5, 5))


SMALL3 = [sd1_rings, sd2_flames, sd3_hatch, sd4_nose_balls, sd5_snore, sd6_bubble_wand, sd7_sneeze, sd8_tile_hug,
          sd9_candles, sd10_spell_name, sd11_tail_chase, sd12_roar, sd13_portrait, sd14_teacup, sd15_footprints]


# ---------------- Pure Suit in green ----------------
GREEN_MAP = {'B': 'G', 'b': 'g', 'C': 'L', 'N': 'g', 'n': 'g'}


def greened(fn):
    def draw(c, f):
        fn(c, f)
        for k, col in list(c.p.items()):
            c.p[k] = GREEN_MAP.get(col, col)
    draw.__name__ = fn.__name__ + '_green'
    draw.__doc__ = fn.__doc__
    return draw


PURE_GREEN = [greened(fn) for fn in R.PS]


# ---------------- Last Tile Catch: fishing rod and crescent moon ----------------
def crescent(c, cx, cy, r, col='y', cut=None):
    """A crescent: a disc with a second disc taken out of its right side."""
    cut = cut if cut is not None else r * 0.6
    for x in range(int(cx - r - 1), int(cx + r + 2)):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r and (x - cx - cut) ** 2 + (y - cy + cut * 0.4) ** 2 > (r * 0.85) ** 2:
                c.px(x, y, col)


def rod(c, x0=1, y0=29, x1=17, y1=4, col='o'):
    c.line(x0, y0, x1, y1, col)
    c.line(x0 + 1, y0, x1 + 1, y1, 't')
    c.disc(x0 + 3, y0 - 4, 1.5, 'S')


def night(c, f, sea=20):
    c.rect(0, 0, 31, sea, 'n')
    for (x, y) in ((4, 3), (26, 6), (20, 2), (9, 9)):
        if (x + f) % 3:
            c.px(x, y, 'W')
    water(c, sea, f)


def lm1_reel_moon(c, f):  # a rod hooks the crescent moon's reflection from the sea and reels it up into the sky
    night(c, f)
    rod(c)
    u = clamp01((f - 3) / 8)
    my = round(lerp(25, 6, u))
    c.line(17, 4, 24, my - 3, 'W')
    crescent(c, 24, my, 4, 'y' if my < 20 else 'Y')
    if f >= 12:
        glint(c, f, (8, 4))


def lm2_moon_hook(c, f):  # the crescent moon is the hook; it dips into the sea and comes up holding the last tile
    night(c, f, 18)
    rod(c, 1, 29, 15, 2)
    d = [0, 3, 6, 9, 10, 10, 8, 5, 2, 0, 0, 0, 0, 0, 0, 0][f]
    hy = 8 + d
    c.line(16, 2, 22, hy - 3, 'W')
    crescent(c, 22, hy, 3.5)
    if f >= 6:
        t(c, 19, hy + 3, 'd', 1, edge='Y' if f >= 9 else 'K')


def lm3_ripples(c, f):  # the line touches the moon's reflection; ripples spread, and the moon tile comes up
    night(c, f, 16)
    crescent(c, 24, 6, 3.5)
    rod(c)
    c.line(17, 4, 15, 18, 'W')
    if f < 8:
        for k in range(3):
            r = (f + k * 2) % 6 + 1
            c.ring(15, 23, r, 'C') if r < 7 else None
        crescent(c, 15, 23, 3, 'y')
    else:
        t(c, 12, 18 - min(f - 8, 4) * 2, 'd', 1, edge='Y')


def moon_tile(c, x, y, edge='K', glow=False):
    """A 7x10 tile whose face is a crescent moon: the last tile, which is the moon."""
    c.rect(x, y, 7, 10, edge)
    c.rect(x + 1, y + 1, 5, 8, 'y' if glow else 'W')
    c.rect(x + 1, y + 8, 5, 1, 'G')
    for (dx, dy) in ((2, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 6), (3, 6), (2, 2), (2, 5)):
        c.px(x + 1 + dx, y + dy, 'O')


def lm4_night_boat(c, f):  # APPROVED (Bryan: no moon in the sky; the catch is the crescent moon itself): a fisher in a little boat reels the crescent moon up out of the sea
    c.rect(0, 0, 31, 22, 'n')
    for (sx, sy) in ((4, 3), (26, 6), (20, 2), (9, 9), (14, 5)):
        if (sx + f) % 3:
            c.px(sx, sy, 'W')
    water(c, 22, f)
    bob = [0, 0, 1, 1][f % 4]
    c.rect(3, 19 + bob, 15, 3, 'o'); c.rect(5, 22 + bob, 11, 1, 't')
    c.disc(10, 15 + bob, 2, 'T'); c.rect(9, 17 + bob, 3, 2, 'B')
    c.line(12, 16 + bob, 24, 6, 'o')
    u = clamp01((f - 6) / 5)
    my = round(lerp(27, 13, u))
    up = f >= 11
    c.line(24, 6, 24, my - 4, 'W')
    crescent(c, 24, my, 4, 'y' if my < 22 else 'o')
    if up:
        for (gx, gy) in ((18, 10), (30, 12), (24, 19)):
            if (gx + f) % 2:
                c.px(gx, gy, 'y')


def lm5_put_back(c, f):  # the rod lifts the crescent moon out of the sea and hangs it back in the sky, where it glows
    night(c, f, 22)
    rod(c, 1, 29, 12, 1)
    u = clamp01((f - 2) / 8)
    x, y = arc((22, 26), (22, 7), u, 0)
    c.line(13, 1, round(x), round(y) - 4, 'W') if f < 11 else None
    crescent(c, round(x), round(y), 4 if f < 11 else 5, 'y' if f < 11 else 'Y')
    if f >= 11:
        c.ring(22, 7, 7, 'o')


def lm6_bent_rod(c, f):  # the rod bends hard: something heavy. Up comes a crescent-shaped tile
    night(c, f, 20)
    bend = [0, 2, 4, 6, 6, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0][f]
    pts = []
    for k in range(9):
        u = k / 8
        pts.append((round(1 + u * 18), round(29 - u * 24 + bend * u * u * 3)))
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], 'o')
        c.line(a[0] + 1, a[1], b[0] + 1, b[1], 't')
    tipx, tipy = 19, 5 + bend * 3
    ty = round(lerp(25, 10, clamp01((f - 6) / 4)))
    c.line(tipx, tipy, 24, ty - 1, 'W')
    c.box(20, ty, 9, 12, 'W', edge='Y' if f >= 10 else 'K')
    crescent(c, 24, ty + 6, 3, 'y')


def lm7_two_moons(c, f):  # a moon in the sky and its twin in the sea; the rod lifts the sea moon up to join it
    night(c, f, 18)
    crescent(c, 22, 6, 4, 'y')
    rod(c)
    u = clamp01((f - 3) / 8)
    y = round(lerp(25, 6, u))
    if f < 11:
        c.line(17, 4, 22, y - 4, 'W')
        crescent(c, 22, y, 4, 'o' if y > 18 else 'y')
    else:
        crescent(c, 22, 6, 5, 'Y')
        glint(c, f, (28, 2))


def lm8_pendulum(c, f):  # the caught crescent swings from the end of the line like a pendulum
    night(c, f, 24)
    rod(c, 1, 29, 15, 2)
    a = math.radians(30 * math.sin(f * math.pi / 4))
    x, y = 16 + 14 * math.sin(a), 2 + 14 * math.cos(a)
    c.line(16, 2, round(x), round(y), 'W')
    crescent(c, round(x), round(y) + 3, 3.5, 'y' if f % 8 < 7 else 'W')


def lm9_falling_stars(c, f):  # each turn of the reel brings down a star; the last turn brings up the crescent tile
    night(c, f, 22)
    rod(c)
    c.disc(4, 25, 2, 'S'); c.line(4, 25, 4 + round(2 * math.cos(f)), 25 + round(2 * math.sin(f)), 'K')
    for k in range(3):
        u = f - k * 3
        if 0 <= u < 3:
            c.line(10 + k * 6 - u, 2 + u * 3, 12 + k * 6 - u, u * 3, 'y')
    if f >= 9:
        ty = round(lerp(24, 8, clamp01((f - 9) / 3)))
        c.line(17, 4, 23, ty, 'W')
        t(c, 20, ty, 'd', 1, edge='Y')
        crescent(c, 23, ty + 5, 2, 'y') if False else None


def lm10_pier(c, f):  # from a pier with a lantern, the crescent-shaped float bobs, dips, and the catch comes up
    night(c, f, 22)
    c.rect(0, 18, 12, 2, 'o'); c.rect(2, 20, 1, 10, 't'); c.rect(9, 20, 1, 10, 't')
    c.rect(3, 13, 3, 4, 'y'); c.rect(4, 11, 1, 2, 'S')
    c.line(8, 17, 20, 4, 'o')
    dip = 3 if f in (4, 6) else 0
    if f < 8:
        c.line(20, 4, 22, 20 + dip, 'W')
        crescent(c, 22, 21 + dip, 2.5)
    else:
        u = clamp01((f - 8) / 3)
        ty = round(lerp(20, 8, u))
        c.line(20, 4, 22, ty, 'W')
        t(c, 19, ty, 'd', 1, edge='Y' if f >= 11 else 'K')


def lm11_line_moon(c, f):  # the cast line itself curls through the air into the shape of a crescent moon
    night(c, f, 24)
    rod(c, 1, 29, 10, 6)
    n = min(f * 6, 70)
    for k in range(n):
        a = math.pi * 0.6 + k / 70 * math.pi * 1.4
        r = 9 - (k / 70) * 2
        c.px(round(19 + r * math.cos(a)), round(12 + r * math.sin(a)), 'W' if f < 12 else 'Y')
    if f >= 12:
        crescent(c, 19, 12, 7, 'y')


def lm12_wall_sea(c, f):  # the wall of tiles is the sea floor; the rod fishes out its very last tile, marked with a moon
    c.rect(0, 0, 31, 16, 'n')
    crescent(c, 26, 5, 3)
    for k in range(7):
        c.rect(1 + k * 4, 24, 4, 6, 'K'); c.rect(2 + k * 4, 25, 2, 4, 'b')
    water(c, 16, f, 'b', 'B')
    for k in range(7):
        c.rect(1 + k * 4, 24, 4, 6, 'K'); c.rect(2 + k * 4, 25, 2, 4, 'G')
    rod(c, 1, 14, 12, 2)
    u = clamp01((f - 4) / 6)
    ty = round(lerp(23, 4, u))
    c.line(13, 2, 15, ty, 'W')
    t(c, 12, ty, 'd', 1, up=f >= 10, edge='Y' if f >= 10 else 'K')
    if f >= 4:
        c.rect(13, 24, 4, 6, 'b')


def lm13_moon_becomes_tile(c, f):  # the hooked crescent leaves the water and turns into the winning tile in mid-air
    night(c, f, 20)
    rod(c)
    u = clamp01((f - 2) / 7)
    y = round(lerp(25, 8, u))
    c.line(17, 4, 23, y - 4, 'W')
    if f < 8:
        crescent(c, 23, y, 4)
    elif f < 10:
        c.disc(23, y, 4, 'y')
    else:
        t(c, 20, y - 4, 'd', 1, edge='Y' if f % 2 else 'K')


def lm14_glow_below(c, f):  # a crescent glows deep under the waves; the rod pulls, and it bursts out in a splash
    night(c, f, 12)
    rod(c, 1, 11, 14, 1)
    u = clamp01((f - 4) / 5)
    y = round(lerp(26, 6, u))
    c.line(15, 1, 22, y - 4, 'W')
    crescent(c, 22, y, 3.5, 'y' if y < 12 else 'o')
    if 7 <= f <= 9:
        c.sparkle(20, 12, 3, 'C'); c.sparkle(26, 12, 2, 'C')


def lm15_bobber_countdown(c, f):  # the float dips once, twice, three times, and on the third the crescent moon pops up
    night(c, f, 22)
    crescent(c, 6, 5, 3, 'S')
    rod(c)
    dips = {2: 2, 5: 2, 8: 3}
    d = dips.get(f, 0)
    if f < 10:
        c.line(17, 4, 23, 20 + d, 'W')
        c.rect(22, 20 + d, 3, 2, 'R'); c.rect(22, 19 + d, 3, 1, 'W')
        for k in range(min(f // 3, 3)):
            c.px(26 + k, 15, 'y')
    else:
        y = round(lerp(20, 8, clamp01((f - 10) / 3)))
        c.line(17, 4, 23, y - 4, 'W')
        crescent(c, 23, y, 4, 'Y')


MOONROD = [lm1_reel_moon, lm2_moon_hook, lm3_ripples, lm4_night_boat, lm5_put_back, lm6_bent_rod, lm7_two_moons,
           lm8_pendulum, lm9_falling_stars, lm10_pier, lm11_line_moon, lm12_wall_sea, lm13_moon_becomes_tile,
           lm14_glow_below, lm15_bobber_countdown]

SHEETS = {'smallthreedragons_r2': SMALL3, 'puresuit_green': PURE_GREEN, 'lasttile_r2': MOONROD}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fns in SHEETS.items():
        s2.sheet(fns, 16, f'{out}/{name}.png')
    del tri
