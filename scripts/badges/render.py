"""Render one strip per badge (32 px tall, frames x 32 px wide) for the app.

Usage: python3 -I scripts/badges/render.py public/badges

The art itself lives in sprites.py, sprites2.py and sprites3.py (the approved drawing
scripts, unchanged). This file only picks which drawing goes into which strip, plus the
generic legendary badge. Frame counts here must match src/lib/badge-art.ts.
"""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
import sprites3 as s3  # noqa: E402


def generic_legendary(c, f):  # a gold-edged ivory tile with a sparkle walking its four corners
    c.box(9, 4, 14, 24, 'W', 'Y')
    corner = [(9, 4), (22, 4), (22, 27), (9, 27)][f // 4]
    c.sparkle(corner[0], corner[1], [1, 2, 2, 1][f % 4])


STRIPS = [
    ('games-50', s2.calendar('49', '50'), 16),
    ('games-100', s2.calendar('99', '100'), 16),
    ('games-150', s2.calendar('149', '150'), 16),
    ('games-200', s2.calendar('199', '200'), 16),
    ('winnings-500', s2.t500, 8),
    ('winnings-1000', s2.t1k, 8),
    ('winnings-1500', s2.t15k, 8),
    ('winnings-2000', s2.t2k, 8),
    ('legendary-thirteen-wonders', s3.c_name_rack, 16),
    ('legendary-generic', generic_legendary, 16),
]


def render(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name, fn, frames in STRIPS:
        path = os.path.join(out_dir, f'{name}.png')
        s2.sheet([fn], frames, path)
        os.remove(path.replace('.png', '_x4.png'))  # the app scales the 32 px strip itself


if __name__ == '__main__':
    render(sys.argv[1])
