/**
 * THE one place the look of every badge lives (spec 7.1). Each badge is a horizontal strip of
 * 32 x 32 frames in public/badges/, drawn by scripts/badges/render.py; frame counts here must
 * match that script. Change a badge's picture or timing here and nowhere else.
 */
/** `restFrame` is the frame shown under reduced motion: the finished picture (the last frame). */
export type BadgeArt = { src: string; frames: number; durationMs: number; restFrame: number };

const calendar = (n: number): BadgeArt => ({ src: `/badges/games-${n}.png`, frames: 16, durationMs: 2000, restFrame: 15 });
const treasure = (n: number): BadgeArt => ({ src: `/badges/winnings-${n}.png`, frames: 8, durationMs: 1000, restFrame: 7 });

/** Games-played and total-winnings ladders, keyed by badge key. */
export const LADDER_ART: Readonly<Record<string, BadgeArt>> = {
  games_50: calendar(50),
  games_100: calendar(100),
  games_150: calendar(150),
  games_200: calendar(200),
  winnings_500: treasure(500),
  winnings_1000: treasure(1000),
  winnings_1500: treasure(1500),
  winnings_2000: treasure(2000),
};

const hand = (tier: 'legendary' | 'rare' | 'uncommon', slug: string): BadgeArt =>
  ({ src: `/badges/${tier}-${slug}.png`, frames: 16, durationMs: 2000, restFrame: 15 });
const legendary = (slug: string) => hand('legendary', slug);
const rare = (slug: string) => hand('rare', slug);
const uncommon = (slug: string) => hand('uncommon', slug);

/**
 * Hand badges, keyed by hand NAME: notable_hands.id differs between databases. Every legendary,
 * rare and uncommon hand in the catalogue today, each Bryan's pick (badge-art DECISIONS.md,
 * 2026-11-27; spec 10). Names must match notable_hands.name exactly.
 */
export const HAND_ART: Readonly<Record<string, BadgeArt>> = {
  'Thirteen Wonders': legendary('thirteen-wonders'),
  'Heavenly Hand': legendary('heavenly-hand'),
  'Earthly Hand': legendary('earthly-hand'),
  'Great Winds': legendary('great-winds'),
  'Four Concealed Pungs': legendary('four-concealed-pungs'),
  'All Honors': legendary('all-honors'),
  'All Green': legendary('all-green'),
  'Nine Gates': legendary('nine-gates'),
  'Big Three Dragons': legendary('big-three-dragons'),
  'Small Four Winds': legendary('small-four-winds'),
  'Small Three Dragons': rare('small-three-dragons'),
  'Pure Suit': rare('pure-suit'),
  'Kong on Kong': rare('kong-on-kong'),
  'Robbing the Kong': rare('robbing-the-kong'),
  'Last Tile Catch': rare('last-tile-catch'),
  'Last Discard Catch': rare('last-discard-catch'),
  'All Pungs': uncommon('all-pungs'),
  'Mixed Suit': uncommon('mixed-suit'),
  'Men Qing': uncommon('men-qing'),
  'Hua Shang': uncommon('hua-shang'),
  'All Simples': uncommon('all-simples'),
  'Ping Hu': uncommon('ping-hu'),
  'Zi Mo': uncommon('zi-mo'),
};

/** Shown for any hand with no art yet, and for anything unknown: never nothing. */
export const GENERIC_LEGENDARY: BadgeArt = { src: '/badges/legendary-generic.png', frames: 16, durationMs: 2000, restFrame: 15 };

export function badgeArt(key: string, handName?: string | null): BadgeArt {
  const ladder = Object.hasOwn(LADDER_ART, key) ? LADDER_ART[key] : undefined;
  if (ladder) return ladder;
  if (handName && Object.hasOwn(HAND_ART, handName)) return HAND_ART[handName];
  return GENERIC_LEGENDARY;
}

/** A hand badge's key: its hand's rarity, then the hand's id (0023). */
const HAND_KEY = /^(legendary|rare|uncommon)_/;

/** What a badge is called, for its aria-label and caption: '100 games', 'Reached +1,000', or the hand name. */
export function badgeLabel(key: string, handName?: string | null): string {
  const games = /^games_(\d+)$/.exec(key);
  if (games) return `${games[1]} games`;
  const winnings = /^winnings_(\d+)$/.exec(key);
  if (winnings) return `Reached +${Number(winnings[1]).toLocaleString('en-US')}`;
  if (HAND_KEY.test(key) && handName) return handName;
  return 'Badge';
}
