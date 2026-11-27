"""Render one strip per badge (32 px tall, frames x 32 px wide) for the app.

Usage: python3 -I scripts/badges/render.py public/badges

The art itself lives in sprites.py, sprites2.py, sprites3.py, legendary*.py, kit.py, others_*.py and
pinghu_skip.py (the approved drawing scripts, unchanged; legendary, rare and uncommon picks recorded in the
badge-art DECISIONS.md, 2026-11-27, "Status" and "SHEETS FOR THE OTHER HANDS"). This file only picks which drawing goes into which strip, plus the
generic legendary badge. Frame counts here must match src/lib/badge-art.ts.
"""
import os
import sys

sys.dont_write_bytecode = True  # keep __pycache__ out of the repo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprites2 as s2  # noqa: E402
import sprites3 as s3  # noqa: E402
import legendary2 as l2  # noqa: E402
import legendary3 as l3  # noqa: E402
import legendary4 as l4  # noqa: E402
import others_rare as orare  # noqa: E402
import others_uncommon as ounc  # noqa: E402
import others_round2 as o2  # noqa: E402
import others_round3 as o3  # noqa: E402
import others_round4 as o4  # noqa: E402
import others_round5 as o5  # noqa: E402
import pinghu_skip as pk  # noqa: E402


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
    ('legendary-heavenly-hand', l4.hh1_beam, 16),
    ('legendary-earthly-hand', l4.ea6_shovel, 16),
    ('legendary-great-winds', l2.gw4_shuangxi, 16),
    ('legendary-four-concealed-pungs', l4.cp5_eyes, 16),
    ('legendary-all-honors', l2.ah2_scroll, 16),
    ('legendary-all-green', l3.ag1_bamboo, 16),
    ('legendary-nine-gates', l3.ng2_tunnel, 16),
    ('legendary-big-three-dragons', l3.bd3_dragon_dance, 16),
    ('legendary-small-four-winds', l2.sw_xi, 16),
    ('legendary-generic', generic_legendary, 16),
    # rare: rows 0-5 of the badge-art approved/rare.png
    ('rare-small-three-dragons', o2.sd11_tail_chase, 16),
    ('rare-pure-suit', o2.PURE_GREEN[0], 16),
    ('rare-kong-on-kong', orare.kk1_sprout_bloom, 16),
    ('rare-robbing-the-kong', orare.rk1_grab, 16),
    ('rare-last-tile-catch', o2.lm4_night_boat, 16),
    ('rare-last-discard-catch', orare.ld4_salmon, 16),
    # uncommon: rows 0-6 of the badge-art approved/uncommon.png
    ('uncommon-all-pungs', ounc.ap4_cards, 16),
    ('uncommon-mixed-suit', o4.mx6_sorted_drop, 16),
    ('uncommon-men-qing', ounc.mq1_door, 16),
    ('uncommon-hua-shang', ounc.hs3_pot_lift, 16),
    ('uncommon-all-simples', o3.sm8_slide_off, 16),
    ('uncommon-ping-hu', pk.sk12_gold_splash, 16),
    ('uncommon-zi-mo', o5.zx24_wall_slam, 16),
]


def render(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for name, fn, frames in STRIPS:
        path = os.path.join(out_dir, f'{name}.png')
        s2.sheet([fn], frames, path)
        os.remove(path.replace('.png', '_x4.png'))  # the app scales the 32 px strip itself


if __name__ == '__main__':
    render(sys.argv[1])
