"""Round 3: Thirteen Wonders. Keep 1, 2, 6, 7 and add six in the same spirit (16 frames)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites as sp  # noqa: E402
import sprites2 as s2  # noqa: E402

# colour marks for the 13 faces at mini size: 1/9 dots, 1/9 bamboo, 1/9 characters, E S W N, red, green, white
MINI = [
    lambda c, x, y: c.rect(x, y + 1, 2, 2, 'B'),
    lambda c, x, y: [c.px(x + (i % 2), y + i, 'B' if i % 2 else 'R') for i in range(4)] and [c.px(x + 1 - (i % 2), y + i, 'G') for i in range(4)],
    lambda c, x, y: (c.rect(x, y + 1, 1, 3, 'G'), c.px(x + 1, y, 'R')),
    lambda c, x, y: (c.rect(x, y, 2, 4, 'G'), c.rect(x, y + 1, 2, 1, 'R')),
    lambda c, x, y: (c.rect(x, y, 2, 1, 'K'), c.rect(x, y + 2, 2, 2, 'R')),
    lambda c, x, y: (c.rect(x, y, 2, 1, 'K'), c.px(x, y + 1, 'K'), c.rect(x, y + 2, 2, 2, 'R')),
    lambda c, x, y: (c.rect(x, y, 2, 1, 'K'), c.rect(x, y + 2, 2, 1, 'K'), c.px(x, y + 1, 'K'), c.px(x, y + 3, 'K')),
    lambda c, x, y: (c.rect(x, y, 2, 1, 'K'), c.px(x + 1, y + 2, 'K'), c.rect(x, y + 3, 2, 1, 'K'), c.px(x, y + 1, 'K')),
    lambda c, x, y: (c.rect(x, y, 1, 4, 'K'), c.rect(x + 1, y + 2, 1, 2, 'K')),
    lambda c, x, y: (c.rect(x, y, 1, 4, 'K'), c.rect(x + 1, y, 1, 4, 'K')),
    lambda c, x, y: (c.rect(x, y, 2, 4, 'R'), c.px(x, y + 1, 'W')),
    lambda c, x, y: (c.rect(x, y, 2, 4, 'G'), c.px(x + 1, y + 2, 'W')),
    lambda c, x, y: (c.rect(x, y, 2, 4, 'B'), c.rect(x, y + 1, 1, 2, 'W')),
]


def mini(c, x, y, i, up=True, edge='K'):
    """A 4x7 tile. Face up shows face i; face down shows the green back."""
    c.rect(x, y, 4, 7, edge)
    if up:
        c.rect(x + 1, y + 1, 2, 5, 'W')
        c.px(x + 1, y + 5, 'G')
        c.px(x + 2, y + 5, 'G')
        MINI[i](c, x + 1, y + 1)
    else:
        c.rect(x + 1, y + 1, 2, 5, 'G')
        c.px(x + 1, y + 1, 'L')


def tile5(c, x, y, i, up=True, edge='K'):
    """A 5x9 tile for the 5-5-3 layout, with room round the face."""
    c.rect(x, y, 5, 9, edge)
    if up:
        c.rect(x + 1, y + 1, 3, 7, 'W')
        c.rect(x + 1, y + 7, 3, 1, 'G')
        MINI[i](c, x + 2 if i not in (1, 3, 9, 10, 11, 12, 4, 5, 6, 7, 8) else x + 1, y + 2)
    else:
        c.rect(x + 1, y + 1, 3, 7, 'G')
        c.rect(x + 1, y + 1, 3, 1, 'L')


def grid_pos(i):
    if i < 10:
        return 1 + (i % 5) * 6, 1 + (i // 5) * 10
    return 7 + (i - 10) * 6, 21


def a_flip(c, f):  # 13 tiles flip face up one by one
    for i in range(13):
        x, y = grid_pos(i)
        tile5(c, x, y, i, up=f >= i, edge='Y' if f in (13, 15) else 'K')
    if f >= 13:
        c.sparkle(28, 25, [2, 1, 2][f - 13])
        c.sparkle(3, 25, [1, 2, 1][f - 13])


def b_yao(c, f):  # a big tile with 幺 and a small 13
    c.box(7, 3, 18, 26, 'W')
    c.rect(8, 25, 16, 3, 'G')
    s2.glyph(c, s2.YAO, 11, 6, 'R')
    s2.text(c, '13', 13, 17, 'K')
    a = [2, 1, 0, 0, 0, 1, 2, 1][f % 8]
    b = [0, 0, 1, 2, 2, 1, 0, 0][f % 8]
    c.sparkle(4, 4, a)
    c.sparkle(27, 27, b)
    c.sparkle(27, 5, [0, 1, 0, 0, 1, 0, 0, 1][f % 8])


def c_name_rack(c, f):  # the 十三幺 banner above the tile rack
    c.box(0, 0, 32, 13, 'r')
    sx = 3 + (f - 1) * 4 if 1 <= f <= 7 else None
    lit = ['y' if (f >= 8 or (sx is not None and sx >= start)) else 'o' for start in (1, 11, 21)]
    s2.glyph(c, s2.SHI, 1, 2, lit[0])
    s2.glyph(c, s2.SAN, 11, 2, lit[1])
    s2.glyph(c, s2.YAO, 21, 2, lit[2])
    for i in range(13):
        x = 3 + i * 2
        c.rect(x, 17, 2, 9, 'W' if i % 2 == 0 else 'v')
        c.rect(x, 18, 2, 2, sp.THIRTEEN[i])
    c.rect(2, 26, 28, 3, 'o')
    c.rect(2, 29, 28, 1, 't')
    c.rect(2, 16, 1, 10, 'K')
    c.rect(29, 16, 1, 10, 'K')
    c.rect(2, 16, 28, 1, 'K')
    if f >= 8:
        c.sparkle(29, 14, [1, 2, 1, 2, 1, 2, 1, 2][f - 8])
        c.sparkle(2, 14, [2, 1, 2, 1, 2, 1, 2, 1][f - 8])
    if sx is not None:
        for j in range(17, 26):
            c.px(sx, j, 'y')
            c.px(sx + 1, j, 'y')


def d_count(c, f):  # a big tile counts from 1 to 13, then flashes
    n = min(f + 1, 13)
    flash = f in (13, 15)
    c.box(7, 3, 18, 26, 'y' if flash else 'W')
    c.rect(8, 25, 16, 3, 'G')
    s = str(n)
    w = s2.text_w(s, 2)
    s2.text(c, s, 16 - w // 2, 9, 'R', 2)
    for i in range(13):
        c.px(9 + (i % 7) * 2, 21 + (i // 7) * 2, 'R' if i < n else 'w')
    if f >= 13:
        c.sparkle(4, 5, [2, 1, 2][f - 13])
        c.sparkle(27, 26, [1, 2, 1][f - 13])


def e_spot(c, f):  # all 13 faces up; a gold light moves tile to tile
    on = f if f < 13 else None
    for i in range(13):
        x, y = grid_pos(i)
        tile5(c, x, y, i, up=True, edge='Y' if (on == i or f >= 13) else 'K')
    if on is not None:
        x, y = grid_pos(on)
        c.rect(x, y, 5, 1, 'y')
    if f >= 13:
        c.sparkle(28, 25, [2, 1, 2][f - 13])
        c.sparkle(3, 25, [1, 2, 1][f - 13])


def f_win(c, f):  # 12 tiles wait on the rack, the 13th drops into the gap
    for i in range(13):
        x = 3 + i * 2
        if i == 6:
            continue
        c.rect(x, 20, 2, 7, 'W' if i % 2 == 0 else 'v')
        c.rect(x, 21, 2, 2, sp.THIRTEEN[i])
    c.rect(2, 27, 28, 2, 'o')
    c.rect(2, 29, 28, 1, 't')
    drop = [0, 2, 5, 9, 13, 16, 19, 20][min(f, 7)]
    x = 14
    y = 1 + drop if f < 7 else 20
    if f < 7:
        sp.mini_tile(c, x - 1, y, 6, 9, sp.m_zhong) if False else mini(c, x - 1, y, 10)
    else:
        c.rect(15, 20, 2, 7, 'y' if f in (8, 10, 12) else 'W')
        c.rect(15, 21, 2, 2, 'R')
        if f >= 8:
            w = s2.text_w('13', 2)
            s2.text(c, '13', 16 - w // 2, 4, 'Y' if f % 2 == 0 else 'y', 2)
            c.sparkle(4, 8, 2 if f % 4 < 2 else 1)
            c.sparkle(27, 8, 1 if f % 4 < 2 else 2)


if __name__ == '__main__':
    out = sys.argv[1]
    keep = [(lambda fn: (lambda c, f: fn(c, f % 8)))(fn) for fn in (sp.tw1, sp.tw2)] + [s2.n6, s2.n7]
    s2.sheet(keep + [a_flip, b_yao, c_name_rack, d_count, e_spot, f_win], 16, f'{out}/thirteen3.png')
