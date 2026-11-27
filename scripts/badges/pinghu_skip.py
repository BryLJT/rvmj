"""Ping Hu 平胡: 15 variations on option 6, the skipping stone (Bryan, 2026-11-27: "lets iterate on the number 6 idea").
Labelled S1-S15. A flat stone skipping straight across calm water: a plain, even run.
Run:  python3 -I tools/pinghu_skip.py <out_dir>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
from kit import t, digit, water, glint, lerp, arc, clamp01  # noqa: E402

HOPS = [(2, 8), (8, 16), (16, 26)]


def hop_pos(f, y0=20, heights=(8, 6, 4), hops=HOPS, frames=4):
    """Where the stone is at frame f: three even hops, then it rests at the end."""
    k = min(f // frames, len(hops) - 1)
    u = (f % frames) / frames if f < frames * len(hops) else 1
    return arc((hops[k][0], y0), (hops[k][1], y0), u, heights[k]), k, u


def stone(c, x, y, col='W'):
    c.rect(round(x) - 1, round(y), 4, 2, col)
    c.rect(round(x) - 1, round(y) + 1, 4, 1, 'S')


def calm(c, y=22, f=0, col='b', top='C'):
    water(c, y, f // 4, col, top)


def sk1_classic(c, f):  # the original, tidied: a white stone skips three times; a ring spreads at each touch
    calm(c)
    (x, y), k, u = hop_pos(f)
    stone(c, x, y)
    for j in range(min(f // 4, 3)):
        c.ring(HOPS[j][1], 22, 1 + (f - (j + 1) * 4) % 3, 'W')


def sk2_numbers(c, f):  # each splash leaves a number: 1, 2, 3, a run
    calm(c)
    (x, y), k, u = hop_pos(f)
    stone(c, x, y)
    for j in range(min(f // 4, 3)):
        digit(c, j + 1, HOPS[j][1], 25, 'Y')


def sk3_tile_skips(c, f):  # a mahjong tile skips across the water like a flat stone
    calm(c, 24)
    (x, y), k, u = hop_pos(f, 22, (9, 7, 5))
    t(c, round(x) - 3, round(y) - 8, 'b', 3, edge='Y' if f >= 12 and f % 2 else 'K')
    for j in range(min(f // 4, 3)):
        c.rect(HOPS[j][1] - 2, 24, 5, 1, 'W')


def sk4_three_lanes(c, f):  # three stones skip side by side in three lanes, perfectly in step
    for lane in range(3):
        y0 = 9 + lane * 9
        c.rect(0, y0 + 2, 31, 1, 'C')
        (x, y), k, u = hop_pos(f, y0, (4, 3, 2))
        stone(c, x, y, ['W', 'v', 'w'][lane])


def sk5_sunset(c, f):  # a stone skips across a calm lake at sunset, leaving rings that stay on the water
    c.rect(0, 0, 31, 22, 'O'); c.rect(0, 0, 31, 8, 'R'); c.disc(24, 18, 4, 'y')
    calm(c, 22, f, 'b', 'O')
    (x, y), k, u = hop_pos(f)
    stone(c, x, y, 'K')
    for j in range(min(f // 4, 3)):
        c.ring(HOPS[j][1], 23, 2, 'y')


def sk6_throw(c, f):  # an arm flicks the stone from the shore, and it skips away across the water
    calm(c, 22)
    c.rect(0, 18, 5, 14, 'G')
    if f < 2:
        c.line(2, 12, 6 + f * 2, 16, 'T'); stone(c, 6 + f * 2, 16)
    else:
        (x, y), k, u = hop_pos(f - 2, 20, (8, 6, 4), [(6, 12), (12, 19), (19, 27)])
        stone(c, x, y)
        c.line(2, 12, 6, 18, 'T')


def sk7_top_down(c, f):  # seen from above: ripples appear one, two, three in a dead-straight line
    c.rect(0, 0, 31, 32, 'b')
    for j in range(3):
        cx = 6 + j * 9
        if f >= 2 + j * 4:
            r = min(f - 2 - j * 4, 4) + 1
            c.ring(cx, 16, r, 'C'); c.ring(cx, 16, max(r - 2, 0.6), 'W')
    x = round(lerp(2, 30, clamp01(f / 13)))
    c.rect(x - 1, 15, 3, 3, 'W')


def sk8_ripples_to_tiles(c, f):  # each ripple the stone leaves turns into a floating tile: 1, 2, 3
    calm(c, 22)
    (x, y), k, u = hop_pos(f)
    if f < 12:
        stone(c, x, y)
    for j in range(min(f // 4, 3)):
        if f >= (j + 1) * 4 + 2:
            t(c, HOPS[j][1] - 3, 17, 'c', j + 1, edge='Y' if f >= 13 and f % 2 else 'K')
        else:
            c.ring(HOPS[j][1], 22, 2, 'W')


def sk9_reeds(c, f):  # a stone skips across a quiet pond past the reeds
    calm(c, 22)
    for x in (1, 3, 28, 30):
        c.rect(x, 10, 1, 13, 'G'); c.rect(x, 8, 1, 3, 'o')
    (x, y), k, u = hop_pos(f, 20, (7, 5, 3), [(5, 11), (11, 18), (18, 25)])
    stone(c, x, y)
    for j in range(min(f // 4, 3)):
        c.px([11, 18, 25][j], 21, 'W')


def sk10_shorter_hops(c, f):  # each hop is shorter than the last, then the stone settles and sinks with a bubble
    calm(c, 22)
    hops = [(2, 14), (14, 22), (22, 27)]
    (x, y), k, u = hop_pos(f, 20, (9, 5, 2), hops)
    if f < 12:
        stone(c, x, y)
    else:
        c.px(27, 24 + (f - 12), 'W'); c.ring(27, 22, 1 + (f - 12), 'C')


def sk11_shore(c, f):  # a child on the shore skips a stone and watches it go
    calm(c, 22)
    c.rect(0, 20, 7, 12, 'y')
    c.disc(3, 9, 2, 'T'); c.rect(2, 11, 3, 6, 'R'); c.rect(2, 17, 1, 3, 'b'); c.rect(4, 17, 1, 3, 'b')
    c.line(5, 12, 8 if f < 2 else 6, 11 if f < 2 else 14, 'T')
    if f >= 2:
        (x, y), k, u = hop_pos(f - 2, 20, (7, 5, 3), [(8, 14), (14, 21), (21, 28)])
        stone(c, x, y)


def sk12_gold_splash(c, f):  # APPROVED: every time the stone touches the water, gold droplets splash up
    calm(c, 19)
    hops = [(3, 11), (11, 19), (19, 26)]
    (x, y), k, u = hop_pos(f, 16, (11, 9, 7), hops)
    x, y = round(x), round(y)
    c.rect(x - 3, y, 6, 2, 'W'); c.rect(x - 3, y + 2, 6, 1, 'S'); c.px(x - 3, y, 'v')
    for j in range(3):
        age = f - (j + 1) * 4
        if 0 <= age < 4:
            sx = hops[j][1]
            for d, h in ((-4, 2), (-2, 4), (0, 5), (2, 4), (4, 2)):
                dy = h - age + (age * age) // 2
                if dy > 0:
                    c.px(sx + d + (d // 2) * age // 2, 18 - dy, 'Y' if abs(d) < 3 else 'y')
            c.rect(sx - 3, 19, 7, 1, 'W') if age < 2 else None
    if f >= 13:
        c.ring(26, 19, f - 11, 'y')


def sk13_counter(c, f):  # a skip counter in the corner ticks up 1, 2, 3 as the stone skips
    calm(c, 22)
    (x, y), k, u = hop_pos(f)
    stone(c, x, y)
    c.box(22, 1, 8, 9, 'n', edge='S')
    digit(c, min(f // 4, 3), 26, 3, 'Y' if f >= 12 else 'W')


def sk14_dotted_trail(c, f):  # the stone leaves a dotted arc trail over each hop
    calm(c, 22)
    (x, y), k, u = hop_pos(f)
    for j in range(min(f // 4 + 1, 3)):
        a, b = HOPS[j]
        last = 1 if j < f // 4 else (f % 4) / 4
        for s in range(0, 9):
            v = s / 8
            if v <= last:
                px, py = arc((a, 20), (b, 20), v, (8, 6, 4)[j])
                if s % 2 == 0:
                    c.px(round(px), round(py), 'v')
    stone(c, x, y)


def sk15_three_tiles(c, f):  # three tiles in a run skip across one after another and land in a row: 4 5 6
    calm(c, 24)
    for j, (n, end) in enumerate(((6, 22), (5, 15), (4, 8))):
        g = f - j * 3
        if g < 0:
            continue
        hops = [(-4, end / 3), (end / 3, end * 2 / 3), (end * 2 / 3, end)]
        (x, y), k, u = hop_pos(g, 22, (6, 4, 2), hops, frames=3)
        t(c, round(x) - 3, round(y) - 8, 'c', n, edge='Y' if f >= 14 and f % 2 else 'K')


SKIP15 = [sk1_classic, sk2_numbers, sk3_tile_skips, sk4_three_lanes, sk5_sunset, sk6_throw, sk7_top_down,
          sk8_ripples_to_tiles, sk9_reeds, sk10_shorter_hops, sk11_shore, sk12_gold_splash, sk13_counter,
          sk14_dotted_trail, sk15_three_tiles]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    s2.sheet(SKIP15, 16, f'{out}/pinghu_skip.png')
    del math, lerp
