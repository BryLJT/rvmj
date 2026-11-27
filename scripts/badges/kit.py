"""Shared drawing pieces for the non-legendary hand badges (others_rare.py, others_uncommon.py)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites as sp  # noqa: E402,F401
import sprites2 as s2  # noqa: E402
from legendary import face, face_w  # noqa: E402,F401
from legendary import tile as htile  # noqa: E402

C = sp.C
tri = s2.tri

DOTS = {1: [(2, 3)], 2: [(2, 1), (2, 5)], 3: [(0, 0), (2, 3), (4, 6)], 4: [(0, 1), (4, 1), (0, 5), (4, 5)],
        5: [(0, 1), (4, 1), (2, 3), (0, 5), (4, 5)], 6: [(0, 0), (4, 0), (0, 3), (4, 3), (0, 6), (4, 6)],
        7: [(0, 0), (2, 1), (4, 2), (0, 4), (4, 4), (0, 6), (4, 6)],
        8: [(0, 0), (4, 0), (0, 2), (4, 2), (0, 4), (4, 4), (0, 6), (4, 6)],
        9: [(0, 0), (2, 0), (4, 0), (0, 3), (2, 3), (4, 3), (0, 6), (2, 6), (4, 6)]}
STICKS = {1: [(2, 1)], 2: [(2, 0), (2, 4)], 3: [(2, 0), (0, 4), (4, 4)], 4: [(0, 0), (4, 0), (0, 4), (4, 4)],
          5: [(0, 0), (4, 0), (2, 2), (0, 4), (4, 4)], 6: [(0, 0), (2, 0), (4, 0), (0, 4), (2, 4), (4, 4)],
          7: [(2, 0), (0, 2), (4, 2), (0, 4), (2, 4), (4, 4), (2, 2)],
          8: [(0, 0), (1, 0), (3, 0), (4, 0), (0, 4), (1, 4), (3, 4), (4, 4)],
          9: [(0, 0), (2, 0), (4, 0), (0, 2), (2, 2), (4, 2), (0, 4), (2, 4), (4, 4)]}


def suit_face(c, x, y, s, n, col=None):
    """Face inside a 5x7 area at (x, y). s: 'd' dots, 'b' bamboo, 'c' characters; or a SMALL honour code."""
    if s == 'd':
        for i, (dx, dy) in enumerate(DOTS[n]):
            c.px(x + dx, y + dy, col or ('R' if n == 1 or (n == 5 and i == 2) else 'B'))
    elif s == 'b':
        for dx, dy in STICKS[n]:
            c.rect(x + dx, y + dy, 1, 3 if n != 1 else 4, col or ('R' if n == 1 else 'G'))
    elif s == 'c':
        s2.text(c, str(n), x + 1, y, col or 'K')
        c.rect(x + 1, y + 6, 3, 1, 'R')
    elif s == 'f':  # a flower tile
        c.rect(x + 2, y + 1, 1, 1, 'R')
        c.rect(x + 1, y + 2, 3, 1, 'R')
        c.px(x + 2, y + 2, 'Y')
        c.rect(x + 2, y + 3, 1, 1, 'R')
        c.rect(x + 2, y + 4, 1, 3, 'G')
        c.px(x + 3, y + 5, 'L')
    else:
        face(c, s, x + 1, y + 1, 1, col)


def t(c, x, y, s='d', n=5, up=True, edge='K', col=None):
    """A 7x10 tile with a suit face (or an honour, or a flower). Face down when up is False."""
    c.rect(x, y, 7, 10, edge)
    if not up:
        c.rect(x + 1, y + 1, 5, 8, 'G')
        c.rect(x + 1, y + 1, 5, 1, 'L')
        return
    c.rect(x + 1, y + 1, 5, 8, 'W')
    c.rect(x + 1, y + 8, 5, 1, 'G')
    suit_face(c, x + 1, y + 1, s, n, col)


def big(c, x, y, s, n, edge='K', k=2):
    """A 13x18 tile with the face drawn at double size."""
    c.rect(x, y, 13, 18, edge)
    c.rect(x + 1, y + 1, 11, 16, 'W')
    c.rect(x + 1, y + 15, 11, 1, 'G')
    tmp = C()
    suit_face(tmp, 0, 0, s, n)
    for (px, py), col in tmp.p.items():
        c.rect(x + 2 + px * 2, y + 1 + py * 2, 2, 2, col)


def glyph(c, rows, x, y, col, k=1):
    for j, row in enumerate(rows):
        for i, b in enumerate(row):
            if b == '#':
                c.rect(x + i * k, y + j * k, k, k, col)


def digit(c, n, cx, y, col, k=1):
    s2.text(c, str(n), cx - s2.text_w(str(n), k) // 2, y, col, k)


def water(c, y, f, col='b', top='B'):
    for x in range(31):
        yy = y + (1 if (x + f) % 6 < 3 else 0)
        c.rect(x, yy, 1, 32 - yy, col)
        c.px(x, yy, top)


def ground(c, y=29, col='t', top='G'):
    c.rect(0, y, 31, 32 - y, col)
    c.rect(0, y, 31, 1, top)


def glint(c, f, a=(27, 4), b=None):
    c.sparkle(a[0], a[1], [1, 2][f % 2])
    if b:
        c.sparkle(b[0], b[1], [2, 1][f % 2])


def lerp(a, b, u):
    return a + (b - a) * u


def arc(a, b, u, h):
    """Point u (0..1) along a jump from a to b that rises h px."""
    return (lerp(a[0], b[0], u), lerp(a[1], b[1], u) - h * 4 * u * (1 - u))


def clamp01(v):
    return max(0.0, min(1.0, v))


PI = math.pi
