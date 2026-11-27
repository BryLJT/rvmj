import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { badgeArt, GENERIC_LEGENDARY, LADDER_ART, LEGENDARY_ART, type BadgeArt } from '../src/lib/badge-art';

/** PNG header: width and height are big-endian u32s at bytes 16-23 (IHDR). */
function pngSize(src: string) {
  const buf = readFileSync(path.join(__dirname, '..', 'public', src));
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

describe('badge art catalogue (spec 7.1)', () => {
  const all: [string, BadgeArt][] = [
    ...Object.entries(LADDER_ART),
    ...Object.entries(LEGENDARY_ART),
    ['generic', GENERIC_LEGENDARY],
  ];

  it.each(all)('every catalogue strip exists and is frames × 32 wide: %s', (_name, art) => {
    const { width, height } = pngSize(art.src);
    expect(width).toBe(art.frames * 32);
    expect(height).toBe(32);
  });

  it.each(all)('reduced motion rests on the finished picture, the last frame: %s', (_name, art) => {
    expect(art.restFrame).toBe(art.frames - 1);
  });

  it('ladder art is keyed by badge key, with its own frames and loop length', () => {
    const games = badgeArt('games_100');
    expect(games.src).toBe('/badges/games-100.png');
    expect(games.frames).toBe(16);
    expect(games.durationMs).toBe(2000);
    const winnings = badgeArt('winnings_1000');
    expect(winnings.frames).toBe(8);
    expect(winnings.durationMs).toBe(1000);
  });

  it('legendary art is keyed by hand name, not id', () => {
    expect(badgeArt('legendary_x', 'Thirteen Wonders').src).toBe('/badges/legendary-thirteen-wonders.png');
  });

  // Every hand the migrations file as legendary has its own picture, so no legendary badge
  // falls back to the generic tile. Names must match notable_hands.name exactly.
  it('has its own art for all ten legendary hands', () => {
    const legendaryHands = ['Thirteen Wonders', 'Heavenly Hand', 'Earthly Hand', 'Great Winds',
      'Four Concealed Pungs', 'All Honors', 'All Green', 'Nine Gates', 'Big Three Dragons', 'Small Four Winds'];
    expect(Object.keys(LEGENDARY_ART).sort()).toEqual([...legendaryHands].sort());
    for (const hand of legendaryHands) expect(badgeArt('legendary_x', hand)).not.toEqual(GENERIC_LEGENDARY);
  });

  it('a legendary hand with no art yet, or no name, gets the generic legendary badge', () => {
    // A made-up hand on purpose: drawing art for a real one later must not break this case.
    expect(badgeArt('legendary_x', 'Zz Fictional Test Hand')).toEqual(GENERIC_LEGENDARY);
    expect(badgeArt('legendary_x', null)).toEqual(GENERIC_LEGENDARY);
  });

  it('an unknown key never throws and never returns undefined', () => {
    expect(badgeArt('nonsense')).toEqual(GENERIC_LEGENDARY);
  });
});

/** The ladder steps 0022 earns (player_badges: games 50-200, winnings 500-2000). A drift on either side must fail here. */
it('has art for exactly the ladder steps the database earns', () => {
  expect(Object.keys(LADDER_ART)).toEqual([
    'games_50', 'games_100', 'games_150', 'games_200',
    'winnings_500', 'winnings_1000', 'winnings_1500', 'winnings_2000',
  ]);
  const sql = readFileSync(path.join(process.cwd(), 'supabase/migrations/0022_achievement_badges.sql'), 'utf8');
  expect(sql).toContain('(values (50), (100), (150), (200))');
  expect(sql).toContain('(values (500), (1000), (1500), (2000))');
});
