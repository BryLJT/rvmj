"""Mixed Suit 混一色, round 4 (Bryan 2026-11-27: "i dont really like the colours and half half colour thing",
confirmed "yea colours are off"). 15 new options with NO two-colour split: real tiles in their normal colours,
one suit (bamboo) mixed with honour tiles (winds and dragons).
Run:  python3 -I tools/others_round4.py <out_dir>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import t, glyph, glint, lerp, arc, clamp01, htile  # noqa: E402
from legendary import YI, SE  # noqa: E402

HUN = ['#..#####.', '.#.#...#.', '...#####.', '#..#...#.', '.#.#####.', '...#.#...', '.#.####.#', '#..#.#..#',
       '...#.####']
X4 = [2, 9, 16, 23]
MIX = [('b', 2), ('E', 0), ('b', 5), ('Z', 0)]       # bamboo, wind, bamboo, dragon


def mt(c, x, y, item, up=True, edge='K'):
    """Draw one tile from a (suit, n) pair: bamboo numbers, or an honour code with n = 0."""
    s, n = item
    if n:
        t(c, x, y, s, n, up=up, edge=edge)
    elif up:
        htile(c, x, y, 7, 10, s, edge=edge)
    else:
        t(c, x, y, up=False, edge=edge)


def mx1_slot_in(c, f):  # honour tiles slide down into the gaps in a row of bamboo tiles
    for i in (0, 2):
        mt(c, X4[i], 16, MIX[i])
    for k, i in enumerate((1, 3)):
        y = round(lerp(-10, 16, clamp01((f - k * 4) / 4)))
        mt(c, X4[i], y, MIX[i], edge='Y' if f >= 12 and f % 2 else 'K')
    c.rect(1, 27, 29, 2, 'o')


def mx2_pung_lands(c, f):  # a pung of East winds drops onto a run of bamboo, making one hand
    for k, n in enumerate((3, 4, 5)):
        t(c, 5 + k * 7, 20, 'b', n)
    for k in range(3):
        y = round(lerp(-12, 8, clamp01((f - k * 2) / 4)))
        htile(c, 5 + k * 7, y, 7, 10, 'E', edge='Y' if f >= 12 and f % 2 else 'K')
    c.rect(4, 30, 23, 1, 'o')


def mx3_cycle(c, f):  # one big tile flips through the hand's faces: bamboo, a wind, bamboo, a dragon
    faces = [('b', 3), ('E', 0), ('b', 7), ('Z', 0)]
    s, n = faces[min(f // 4, 3)]
    w = [13, 13, 7, 1][f % 4] if f < 15 else 13
    c.rect(15 - w // 2, 5, w, 21, 'K')
    if w > 2:
        c.rect(15 - w // 2 + 1, 6, w - 2, 19, 'W'); c.rect(15 - w // 2 + 1, 23, w - 2, 1, 'G')
    if w == 13:
        tmp = s2.C if False else None
        if n:
            from kit import suit_face
            from sprites import C
            tc = C(); suit_face(tc, 0, 0, s, n)
            for (px, py), col in tc.p.items():
                c.rect(10 + px * 2, 8 + py * 2, 2, 2, col)
        else:
            from legendary import face, face_w
            face(c, s, 15 - face_w(s, 2) // 2, 9, 2)
        del tmp
    for k in range(4):
        c.rect(8 + k * 4, 28, 3, 2, 'Y' if k <= f // 4 else 's')


def mx4_two_stacks(c, f):  # a stack of bamboo and a stack of honours deal out together into one row
    order = [('b', 2), ('F', 0), ('b', 6), ('E', 0)]
    for k, item in enumerate(order):
        u = clamp01((f - k * 3) / 3)
        sx = 3 if item[1] else 21
        x, y = arc((sx, 2), (X4[k], 18), u, 6)
        if u > 0:
            mt(c, round(x), round(y), item, edge='Y' if f >= 13 and f % 2 else 'K')
    t(c, 3, 2, up=False); htile(c, 21, 2, 7, 10, 'N') if f < 12 else None


def mx5_fan_flip(c, f):  # a fan of face-down tiles flips over one by one: bamboo, wind, bamboo, dragon
    items = [('b', 1), ('W', 0), ('b', 4), ('F', 0)]
    for k, item in enumerate(items):
        a = (k - 1.5) * 0.42
        x = 15 + math.sin(a) * 18 - 3
        y = 30 - math.cos(a) * 18 - 4
        mt(c, round(x), round(y), item, up=f >= 2 + k * 3, edge='Y' if f >= 13 and f % 2 else 'K')


def mx6_sorted_drop(c, f):  # APPROVED: tiles drop one by one into a neat line: the bamboo run first, then the honours
    items = [('b', 1), ('b', 2), ('b', 3), ('S', 0)]
    for k, item in enumerate(items):
        u = clamp01((f - k * 3) / 3)
        y = round(lerp(-10, 14, u))
        mt(c, X4[k], y, item, edge='Y' if f >= 13 and f % 2 else 'K')
    c.rect(1, 25, 30, 2, 'o')


def mx7_jar(c, f):  # a glass jar of tiles is shaken: bamboo and honour tiles tumble together
    c.rect(7, 4, 1, 26, 'W'); c.rect(23, 4, 1, 26, 'W'); c.rect(7, 29, 17, 1, 'W'); c.rect(9, 2, 13, 2, 'o')
    sh = [0, 1, 0, -1][f % 4] if f < 12 else 0
    spots = [(9, 19), (15, 18), (11, 9), (16, 8)]
    items = [('b', 3), ('Z', 0), ('E', 0), ('b', 6)]
    for k, ((x, y), item) in enumerate(zip(spots, items)):
        dy = round(2 * math.sin(f + k)) if f < 12 else 0
        mt(c, x + sh, y + dy, item)


def mx8_scale(c, f):  # a balance scale: bamboo tiles on one pan, honour tiles on the other, and it levels out
    tilt = [4, 3, 2, 1, 0, -1, 0, 0][min(f // 2, 7)]
    c.rect(15, 6, 1, 22, 'S'); c.rect(9, 28, 13, 2, 'S')
    c.line(2, 8 - tilt, 28, 8 + tilt, 'S')
    for side, (x, item) in enumerate(((1, ('b', 4)), (21, ('N', 0)))):
        y = 8 + (-tilt if side == 0 else tilt)
        c.line(x + 3, y, x, y + 9, 's'); c.line(x + 3, y, x + 7, y + 9, 's')
        c.rect(x - 1, y + 19, 10, 1, 'S')
        mt(c, x, y + 9, item)


def mx9_train(c, f):  # a little train: a red dragon engine pulling bamboo carriages
    c.rect(0, 26, 31, 1, 'S')
    x0 = round(lerp(-28, 2, clamp01(f / 10)))
    htile(c, x0 + 21, 15, 7, 10, 'Z')
    c.rect(x0 + 24, 12, 2, 3, 'K')
    for k, n in enumerate((2, 3, 4)):
        t(c, x0 + k * 7, 15, 'b', n)
    for k in range(4):
        c.disc(x0 + 3 + k * 7, 26, 1.2, 'K')
    if f >= 10:
        c.rect(x0 + 24, 9 - (f % 3), 2, 2, 'w')


def mx10_tower(c, f):  # a tower is stacked tile by tile, bamboo and honours mixed together
    items = [('b', 2), ('E', 0), ('b', 5), ('F', 0)]
    for k, item in enumerate(items):
        if f < k * 3:
            continue
        y = 20 - k * 6 if f >= k * 3 + 2 else 20 - k * 6 - (k * 3 + 2 - f) * 4
        mt(c, 12, y, item, edge='Y' if f >= 13 and f % 2 else 'K')
    c.rect(6, 30, 19, 1, 'o')


def mx11_grid_flip(c, f):  # a 2x2 grid of tiles turns face up: two bamboo, two honours
    items = [('b', 3), ('Z', 0), ('E', 0), ('b', 8)]
    for k, item in enumerate(items):
        x, y = (6 + (k % 2) * 12, 3 + (k // 2) * 14)
        mt(c, x, y, item, up=f >= 2 + k * 3, edge='Y' if f >= 13 and f % 2 else 'K')


def mx12_name_banner(c, f):  # the name 混一色 lights on a banner over a hand of bamboo and honour tiles
    c.box(0, 0, 31, 13, 'g')
    for i, g in enumerate((HUN, YI, SE)):
        glyph(c, g, 1 + i * 10, 2, 'y' if f >= 2 + i * 3 else 'L')
    for k, item in enumerate(MIX):
        mt(c, X4[k], 17, item, up=f >= 1 + k * 2)
    if f >= 12:
        glint(c, f, (29, 15), (2, 15))


def mx13_wok(c, f):  # a wok tosses the tiles: bamboo and honours flip up together and land mixed
    for j in range(5):
        w = 25 - j * 4
        c.rect(15 - w // 2, 24 + j, w, 1, 'S' if j else 'W')
    c.rect(27, 24, 4, 2, 'o')
    u = (f % 8) / 8
    items = [('b', 2), ('E', 0), ('Z', 0)]
    for k, item in enumerate(items):
        x, y = arc((6 + k * 7, 14), (6 + ((k + 1) % 3) * 7, 14), u, 12)
        mt(c, round(x), round(y), item)


def mx14_puzzle_gap(c, f):  # a row of bamboo tiles has one gap; an honour tile slides in and fits it exactly
    for k in (0, 1, 3):
        t(c, X4[k], 12, 'b', (2, 3, 0, 4)[k] or 4)
    u = clamp01(f / 8)
    x = round(lerp(16, 16, u)); y = round(lerp(-10, 12, u))
    htile(c, x, y, 7, 10, 'F', edge='Y' if f >= 9 and f % 2 else 'K')
    if f >= 9:
        glint(c, f, (15, 28))


def mx15_dealer(c, f):  # a dealer's hand slides out tiles one at a time: bamboo, honour, bamboo, honour
    c.rect(0, 26, 31, 4, 'G'); c.rect(0, 26, 31, 1, 'g')
    for k, item in enumerate(MIX):
        if f >= 2 + k * 3:
            x = round(lerp(28, X4[k], clamp01((f - 2 - k * 3) / 2)))
            mt(c, x, 15, item)
    hx = 24 if f % 3 else 22
    c.rect(hx, 9, 7, 5, 'T')


MIXED15 = [mx1_slot_in, mx2_pung_lands, mx3_cycle, mx4_two_stacks, mx5_fan_flip, mx6_sorted_drop, mx7_jar,
           mx8_scale, mx9_train, mx10_tower, mx11_grid_flip, mx12_name_banner, mx13_wok, mx14_puzzle_gap,
           mx15_dealer]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(MIXED15, 16, f'{out}/mixedsuit_r4.png')
