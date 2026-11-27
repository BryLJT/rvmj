"""Legendary-hand badges, round 1: Great Winds, Small Four Winds, All Honors (10 options each, 16 frames).

Each option is a template that takes a HAND spec, so every hand gets the same 10 ideas drawn with its own
name and tiles. Run:  python3 -I tools/legendary.py <out_dir>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites as sp  # noqa: E402
import sprites2 as s2  # noqa: E402

F = 16  # frames per loop

# ---- 9x9 name characters (same style as s2.SHI / SAN / YAO) ----
DA = ['....#....', '....#....', '#########', '....#....', '...#.#...', '..#...#..', '.#.....#.', '#.......#', '.........']
SI = ['#########', '#..#.#..#', '#..#.#..#', '#..#.#..#', '#.#...###', '##......#', '#.......#', '#########', '.........']
XI = ['....#....', '.#######.', '....#....', '..#####..', '..#...#..', '..#####..', '#########', '..#...#..', '..#####..']
XIAO = ['....#....', '....#....', '.#..#..#.', '.#..#..#.', '#...#...#', '#...#...#', '....#....', '...##....', '.........']
ZI = ['....#....', '#########', '#.......#', '..#####..', '.....#...', '#########', '....#....', '....#....', '...##....']
YI = ['.........', '.........', '.........', '.........', '#########', '.........', '.........', '.........', '.........']
SE = ['..#......', '.#####...', '#....#...', '.#######.', '.#..#..#.', '.#######.', '.#.......', '.#......#', '..#######']

# ---- 3x5 tile faces: winds as letters, dragons as small marks ----
SMALL = {
    'E': (['###', '#..', '###', '#..', '###'], 'K'),
    'S': (['###', '#..', '###', '..#', '###'], 'K'),
    'W': (['#.#', '#.#', '###', '###', '#.#'], 'K'),
    'N': (['##.', '#.#', '#.#', '#.#', '#.#'], 'K'),
    'Z': (['.#.', '###', '#.#', '###', '.#.'], 'R'),   # red dragon 中
    'F': (['#.#', '.#.', '###', '.#.', '#.#'], 'G'),   # green dragon 發
    'B': (['###', '#.#', '#.#', '#.#', '###'], 'B'),   # white dragon 白 (blue frame)
}


def face_w(code, k=1):
    if k == 2 and code in 'ESWN':
        return len(s2.FONT[code][0]) * 2
    return 3 * k


def face(c, code, x, y, k=1, col=None):
    """At k=2 the winds use the wider letters from sprites2.FONT; x is the left edge for that width."""
    rows, base = SMALL[code]
    if k == 2 and code in 'ESWN':
        rows = [r.replace('1', '#') for r in s2.FONT[code]]
    for j, row in enumerate(rows):
        for i, b in enumerate(row):
            if b == '#':
                c.rect(x + i * k, y + j * k, k, k, col or base)


def tile(c, x, y, w, h, code, up=True, edge='K', k=1):
    """Ivory tile with a dark edge, a green strip at the bottom, the face centred. Face down = green back."""
    c.rect(x, y, w, h, edge)
    if not up:
        c.rect(x + 1, y + 1, w - 2, h - 2, 'G')
        c.rect(x + 1, y + 1, w - 2, 1, 'L')
        return
    c.rect(x + 1, y + 1, w - 2, h - 2, 'W')
    c.rect(x + 1, y + h - 2, w - 2, 1, 'G')
    gw, gh = face_w(code, k), 5 * k
    face(c, code, x + (w - gw) // 2, y + 1 + (h - 3 - gh) // 2, k)


HANDS = {
    'greatwinds': {
        'name': [DA, SI, XI],
        'melds': [('E', 3), ('S', 3), ('W', 3), ('N', 3)],
        'four': [('E', 3), ('S', 3), ('W', 3), ('N', 3)],
    },
    'smallwinds': {
        'name': [XIAO, SI, XI],
        'melds': [('E', 3), ('S', 3), ('W', 3), ('N', 2)],
        'four': [('E', 3), ('S', 3), ('W', 3), ('N', 2)],
    },
    'allhonors': {
        'name': [ZI, YI, SE],
        'melds': [('E', 3), ('N', 3), ('Z', 3), ('F', 3), ('B', 2)],
        'four': [('E', 3), ('N', 3), ('Z', 3), ('F', 3)],
    },
}

def banner(c, hand, lit, y=0):
    """The red name banner (as in Thirteen Wonders design C). lit = three bools."""
    c.box(0, y, 32, 13, 'r')
    for i, g in enumerate(hand['name']):
        s2.glyph(c, g, 1 + i * 10, y + 2, 'y' if lit[i] else 'o')


def corner_glitter(c, f, y=14):
    if f >= 8:
        c.sparkle(29, y, [1, 2][f % 2])
        c.sparkle(2, y, [2, 1][f % 2])


def four_x(n, w=7):  # left edges for n tiles w wide whose borders touch, centred
    x0 = (32 - n * w) // 2
    return [x0 + i * w for i in range(n)]


def letter_rack(c, sets, y, f_shine=None, hide_last=False, edge='K'):
    """Four 7x10 letter tiles on a wooden rack; gold pips on the wood count each set."""
    xs = four_x(len(sets))
    for i, (x, (code, k)) in enumerate(zip(xs, sets)):
        if hide_last and i == len(sets) - 1:
            continue
        tile(c, x, y, 7, 10, code, edge=edge)
    c.rect(xs[0] - 1, y + 10, len(sets) * 7 + 2, 3, 'o')
    c.rect(xs[0] - 1, y + 13, len(sets) * 7 + 2, 1, 't')
    for i, (x, (code, k)) in enumerate(zip(xs, sets)):
        for p in range(k):
            c.px(x + 3 - (k - 1) + p * 2, y + 11, 'y')
    if f_shine is not None:
        for j in range(y + 1, y + 9):
            for dx in (0, 1):
                if c.p.get((f_shine + dx, j)) in ('W', 'G'):
                    c.px(f_shine + dx, j, 'y')
    return xs


def o1_name_rack(h):  # the Thirteen Wonders layout: shine sweeps the rack, the name lights as it passes
    def draw(c, f):
        sx = 2 + (f - 1) * 4 if 1 <= f <= 7 else None
        lit = [f >= 8 or (sx is not None and sx >= 1 + i * 10) for i in range(3)]
        banner(c, h, lit)
        letter_rack(c, h['four'], 16, f_shine=sx)
        corner_glitter(c, f)
    return draw


def stack(c, x, y, code, count, up, edge='K'):
    """A set shown as tiles stacked one behind another: the back tiles peek out 2 px above."""
    for b in range(count - 1, 0, -1):
        c.rect(x, y - 2 * b, 7, 10, 'K')
        c.rect(x + 1, y - 2 * b + 1, 5, 1, 'v' if up else 'G')
    tile(c, x, y, 7, 10, code, up=up, edge=edge)


def o2_name_flip(h):  # name banner; the four sets flip face up one by one
    def draw(c, f):
        banner(c, h, [f >= 2, f >= 4, f >= 7])
        for i, (x, (code, k)) in enumerate(zip(four_x(4), h['four'])):
            stack(c, x, 20, code, k, up=f >= 1 + i * 2, edge='Y' if f in (9, 11) else 'K')
        if f >= 8:
            c.sparkle(29, 15, [1, 2][f % 2])
            c.sparkle(2, 15, [2, 1][f % 2])
    return draw


def cycle_seq(h):
    melds = h['melds']
    per = 12 // len(melds)
    return [code for code, _ in melds for _ in range(per)]


def pips(c, melds, y, shown):
    """One pip per tile, grouped by set; the first `shown` sets are gold."""
    n = sum(k for _, k in melds)
    gaps = [1] * (len(melds) - 1)
    w = n * 2 - 1 + sum(gaps)
    if w % 2:
        gaps[-1] = 0
        w -= 1
    x = (32 - w) // 2
    for mi, (_, k) in enumerate(melds):
        for _ in range(k):
            c.rect(x, y, 1, 2, 'Y' if mi < shown else 's')
            x += 2
        x += gaps[mi] if mi < len(gaps) else 0


def o3_cycle(h):  # one big tile shows each set's face in turn; pips below count the tiles
    seq = cycle_seq(h)
    per = len(seq) // len(h['melds'])
    def draw(c, f):
        done = f >= len(seq)
        code = seq[min(f, len(seq) - 1)]
        tile(c, 8, 1, 16, 23, code, edge='Y' if done and f % 2 == 0 else 'K', k=2)
        pips(c, h['melds'], 27, len(h['melds']) if done else f // per + 1)
        if done:
            c.sparkle(4, 4, [2, 1][f % 2])
            c.sparkle(27, 20, [1, 2][f % 2])
    return draw


def o4_scroll(h):  # a vertical name scroll in the middle; two sets each side flip up with it
    def draw(c, f):
        c.box(10, 0, 12, 32, 'r')
        for i, g in enumerate(h['name']):
            s2.glyph(c, g, 11, 1 + i * 10, 'y' if f >= 2 + i * 2 else 'o')
        pos = [(2, 4), (2, 18), (23, 4), (23, 18)]
        for i, ((x, y), (code, k)) in enumerate(zip(pos, h['four'])):
            up = f >= 1 + i * 2
            tile(c, x, y, 7, 10, code, up=up, edge='Y' if f >= 8 and f % 2 == 0 else 'K')
            for p in range(k):
                c.px(x + 3 - (k - 1) + p * 2, y + 11, 'Y' if up else 's')
    return draw


def o5_grid(h):  # four big tiles in a 2x2 grid light up in order; dots in the green strip count the set
    def draw(c, f):
        pos = [(1, 1), (17, 1), (1, 17), (17, 17)]
        for i, ((x, y), (code, k)) in enumerate(zip(pos, h['four'])):
            on = f >= i * 3
            gold = on and (f < (i + 1) * 3 or f >= 12)
            c.rect(x, y, 14, 14, 'Y' if gold else 'K')
            c.rect(x + 1, y + 1, 12, 12, 'W' if on else 'v')
            face(c, code, x + (14 - face_w(code, 2)) // 2, y + 2, 2, None if on else 'w')
            for p in range(k):
                c.px(x + 7 - k + p * 2, y + 12, 'Y' if on else 'w')
        if f >= 12:
            c.sparkle(15, 15, [2, 1][f % 2])
    return draw


def columns(h):
    """Each set is a column of 7x8 tiles that share edges; columns side by side. Returns [(x, y, code, set)]."""
    out = []
    xs = four_x(4)
    top = (32 - (3 * 7 + 1)) // 2
    for si, (x, (code, k)) in enumerate(zip(xs, h['four'])):
        for t in range(k):
            out.append((x, top + (3 - k) * 7 + t * 7, code, si))
    return out


def o6_flip_all(h):  # every tile starts face down and flips up one by one, set by set
    tiles = columns(h)
    def draw(c, f):
        n = len(tiles)
        for i, (x, y, code, si) in enumerate(tiles):
            tile(c, x, y, 7, 8, code, up=f >= i * 12 // n, edge='Y' if f >= 13 and f % 2 else 'K')
        if f >= 12:
            c.sparkle(16, 2, [2, 1][f % 2])
    return draw


def o7_spotlight(h):  # all tiles face up; a gold light moves set by set, then all glow
    tiles = columns(h)
    def draw(c, f):
        on = f // 3 if f < 12 else None
        for x, y, code, si in tiles:
            tile(c, x, y, 7, 8, code, edge='Y' if (on == si or (on is None and f % 2 == 0)) else 'K')
        if on is None:
            c.sparkle(16, 2, [2, 1][f % 2])
    return draw


def o8_slide_in(h):  # the rack waits on its last tile; it slides in from the right, then the name lights
    def draw(c, f):
        xs = letter_rack(c, h['four'], 2, hide_last=True)
        code = h['four'][-1][0]
        if f < 6:
            x = xs[-1] + [9, 7, 5, 3, 1, 0][f]
            tile(c, x, 2, 7, 10, code)
        else:
            tile(c, xs[-1], 2, 7, 10, code, edge='Y' if f in (6, 8) else 'K')
        banner(c, h, [f >= 8, f >= 10, f >= 12], y=19)
        if f >= 12:
            c.sparkle(29, 17, [1, 2][f % 2])
            c.sparkle(2, 17, [2, 1][f % 2])
    return draw


def o9_name_tile(h):  # name banner; one tile under it shows each face in turn while the name lights
    seq = [code for code, _ in h['melds']]
    def draw(c, f):
        step = 12 // len(seq)
        i = min(f // step, len(seq) - 1)
        done = f >= step * len(seq)
        banner(c, h, [done or f >= 2, done or f >= 6, done])
        tile(c, 9, 15, 14, 16, seq[i], edge='Y' if done and f % 2 == 0 else 'K', k=2)
        for p in range(len(seq)):
            col = 'Y' if (p <= i or done) else 's'
            c.rect(5, 17 + p * 3, 2, 2, col)
            c.rect(25, 17 + p * 3, 2, 2, col)
    return draw


def o10_towers(h):  # each set builds up as a tower of tiles, tile by tile
    def draw(c, f):
        sets = h['four']
        xs = four_x(4)
        order = [(si, t) for si, (_, k) in enumerate(sets) for t in range(k)]
        done = f >= len(order)
        c.rect(1, 29, 30, 2, 'o')
        c.rect(1, 31, 30, 1, 't')
        for si, t in order[:min(f + 1, len(order))]:
            tile(c, xs[si], 21 - t * 8, 7, 8, sets[si][0], edge='Y' if done and f % 2 == 0 else 'K')
        if done:
            c.sparkle(16, 3, [2, 1][f % 2])
    return draw


TEMPLATES = [o1_name_rack, o2_name_flip, o3_cycle, o4_scroll, o5_grid, o6_flip_all, o7_spotlight, o8_slide_in,
             o9_name_tile, o10_towers]


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, h in HANDS.items():
        s2.sheet([t(h) for t in TEMPLATES], F, f'{out}/{name}.png')
