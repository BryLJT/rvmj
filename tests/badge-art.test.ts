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

  it('a legendary hand with no art yet, or no name, gets the generic legendary badge', () => {
    expect(badgeArt('legendary_x', 'Nine Gates')).toEqual(GENERIC_LEGENDARY);
    expect(badgeArt('legendary_x', null)).toEqual(GENERIC_LEGENDARY);
  });

  it('an unknown key never throws and never returns undefined', () => {
    expect(badgeArt('nonsense')).toEqual(GENERIC_LEGENDARY);
  });
});
