import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

const mocks = vi.hoisted(() => ({
  createServerSupabase: vi.fn(),
  createAdminClient: vi.fn(),
}));
vi.mock('../../src/lib/supabase/server', () => ({ createServerSupabase: mocks.createServerSupabase }));
vi.mock('../../src/lib/supabase/admin', () => ({ createAdminClient: mocks.createAdminClient }));

import { getMatchBadges, getMyBadges, saveBadgeSlots } from '../../src/lib/actions/badges';

const USER = '33333333-3333-3333-3333-333333333333';
const WONDERS = 'aaaaaaaa-0000-0000-0000-000000000001';
const GATES = 'aaaaaaaa-0000-0000-0000-000000000002';

const signedInAs = (user: { id: string } | null) =>
  mocks.createServerSupabase.mockResolvedValue({ auth: { getUser: vi.fn(async () => ({ data: { user } })) } });

type Result = { data: unknown; error: unknown };

/** A query builder that answers with `result` however the chain ends (awaited, or maybeSingle()). */
const query = (result: Result) => {
  const chain: Record<string, unknown> = {};
  for (const step of ['select', 'eq', 'in', 'order']) chain[step] = vi.fn(() => chain);
  chain.maybeSingle = vi.fn(async () => result);
  chain.then = (resolve: (value: Result) => unknown, reject: (reason: unknown) => unknown) =>
    Promise.resolve(result).then(resolve, reject);
  return chain;
};

const ladderRow = (key: string) => ({ player_id: USER, badge_key: key, hand_name: null, earned_game_id: 'g', earned_at: 't' });

const admin = ({
  rpc = {} as Record<string, Result>,
  tables = {} as Record<string, Result>,
} = {}) => {
  const answers: Record<string, Result> = {
    player_badges: { data: [], error: null },
    displayed_badges: { data: [], error: null },
    badge_progress: { data: [{ games_played: 0, best_total: 0 }], error: null },
    set_badge_slots: { data: null, error: null },
    ...rpc,
  };
  const rows: Record<string, Result> = {
    player_badge_slots: { data: null, error: null },
    notable_hands: { data: [], error: null },
    ...tables,
  };
  const client = {
    rpc: vi.fn(async (name: string) => answers[name]),
    from: vi.fn((table: string) => query(rows[table])),
  };
  mocks.createAdminClient.mockReturnValue(client);
  return client;
};

beforeEach(() => {
  vi.clearAllMocks();
  signedInAs({ id: USER });
  // Failures are logged as '[badges]' by design; keep that out of the test output.
  vi.spyOn(console, 'error').mockImplementation(() => {});
});
afterEach(() => vi.mocked(console.error).mockRestore());

describe('saveBadgeSlots', () => {
  it('saves five slots for the signed-in player', async () => {
    const client = admin();
    const slots = ['games_100', null, 'winnings_500', null, null];
    expect(await saveBadgeSlots(slots)).toEqual({ status: 'saved' });
    expect(client.rpc).toHaveBeenCalledWith('set_badge_slots', { p_player_id: USER, p_slots: slots });
  });

  it('goes back to automatic with p_slots null', async () => {
    const client = admin();
    expect(await saveBadgeSlots(null)).toEqual({ status: 'saved' });
    expect(client.rpc).toHaveBeenCalledWith('set_badge_slots', { p_player_id: USER, p_slots: null });
  });

  it('reports an expired session without touching the database', async () => {
    signedInAs(null);
    const client = admin();
    expect(await saveBadgeSlots(null)).toEqual({ status: 'expired' });
    expect(client.rpc).not.toHaveBeenCalled();
  });

  /** The browser can send anything; the slots it sends never choose whose row they land on. */
  it('names the player from the session, never from the caller', async () => {
    const client = admin();
    await (saveBadgeSlots as (...args: unknown[]) => Promise<unknown>)([null, null, null, null, null], 'someone-else');
    expect(client.rpc).toHaveBeenCalledWith('set_badge_slots', { p_player_id: USER, p_slots: [null, null, null, null, null] });
  });

  it.each(['badge not earned', 'badge placed twice', 'five slots expected', 'no such player'])(
    'reports the refusal "%s" as invalid', async (message) => {
      admin({ rpc: { set_badge_slots: { data: null, error: { message } } } });
      expect(await saveBadgeSlots(['games_50', null, null, null, null])).toEqual({ status: 'invalid' });
    });

  it('reports any other database error as a failure', async () => {
    admin({ rpc: { set_badge_slots: { data: null, error: { message: 'connection reset' } } } });
    expect(await saveBadgeSlots(['games_50', null, null, null, null])).toEqual({ status: 'failed' });
  });

  it('refuses a malformed arrangement without calling the database', async () => {
    const client = admin();
    expect(await saveBadgeSlots(['games_50'])).toEqual({ status: 'invalid' });
    expect(await saveBadgeSlots([1, null, null, null, null] as unknown as string[])).toEqual({ status: 'invalid' });
    expect(client.rpc).not.toHaveBeenCalled();
  });

  it('reports a thrown error as a failure', async () => {
    mocks.createAdminClient.mockImplementation(() => { throw new Error('no env'); });
    expect(await saveBadgeSlots(null)).toEqual({ status: 'failed' });
  });
});

describe('getMyBadges', () => {
  const everything = () => admin({
    rpc: {
      player_badges: {
        data: [
          ladderRow('winnings_1000'), ladderRow('games_200'), ladderRow('games_50'), ladderRow('winnings_500'),
          ladderRow('games_150'), ladderRow('winnings_2000'), ladderRow('games_100'), ladderRow('winnings_1500'),
          { player_id: USER, badge_key: 'uncommon_u-allp', hand_name: 'All Pungs', earned_game_id: 'g', earned_at: 't' },
          { player_id: USER, badge_key: `legendary_${WONDERS}`, hand_name: 'Thirteen Wonders', earned_game_id: 'g', earned_at: 't' },
          { player_id: USER, badge_key: 'rare_r-pure', hand_name: 'Pure Suit', earned_game_id: 'g', earned_at: 't' },
        ],
        error: null,
      },
      displayed_badges: {
        data: [
          { player_id: USER, slot: 3, badge_key: 'games_200', hand_name: null },
          { player_id: USER, slot: 1, badge_key: `legendary_${WONDERS}`, hand_name: 'Thirteen Wonders' },
        ],
        error: null,
      },
      badge_progress: { data: [{ games_played: 214, best_total: 2140 }], error: null },
    },
    tables: {
      player_badge_slots: { data: { slots: [`legendary_${WONDERS}`, null, 'games_200', null, null] }, error: null },
      notable_hands: {
        data: [
          { id: 'u-zimo', name: 'Zi Mo', rarity: 'uncommon' }, { id: 'r-pure', name: 'Pure Suit', rarity: 'rare' },
          { id: WONDERS, name: 'Thirteen Wonders', rarity: 'legendary' }, { id: 'u-allp', name: 'All Pungs', rarity: 'uncommon' },
          { id: GATES, name: 'Nine Gates', rarity: 'legendary' }, { id: 'r-kong', name: 'Kong on Kong', rarity: 'rare' },
        ],
        error: null,
      },
    },
  });

  it('lists every games step, every winnings step and every hand of every rarity', async () => {
    everything();
    const result = await getMyBadges();
    if (result.status !== 'ok') throw new Error(`expected ok, got ${result.status}`);
    expect(result.earned.map((badge) => badge.key)).toEqual([
      'games_50', 'games_100', 'games_150', 'games_200',
      'winnings_500', 'winnings_1000', 'winnings_1500', 'winnings_2000',
      `legendary_${WONDERS}`, 'rare_r-pure', 'uncommon_u-allp',
    ]);
    expect(result.earned.at(-3)).toEqual({ key: `legendary_${WONDERS}`, handName: 'Thirteen Wonders' });
    // Every hand, keyed by its rarity, in the order legendary, rare, uncommon, each by name (spec 10).
    expect(result.handCatalogue).toEqual([
      { key: `legendary_${GATES}`, handName: 'Nine Gates' },
      { key: `legendary_${WONDERS}`, handName: 'Thirteen Wonders' },
      { key: 'rare_r-kong', handName: 'Kong on Kong' },
      { key: 'rare_r-pure', handName: 'Pure Suit' },
      { key: 'uncommon_u-allp', handName: 'All Pungs' },
      { key: 'uncommon_u-zimo', handName: 'Zi Mo' },
    ]);
    expect(result.progress).toEqual({ gamesPlayed: 214, bestTotal: 2140 });
  });

  it('pads displayed to five entries, by slot, with empty slots as null', async () => {
    everything();
    const result = await getMyBadges();
    if (result.status !== 'ok') throw new Error(`expected ok, got ${result.status}`);
    expect(result.displayed).toEqual([
      { key: `legendary_${WONDERS}`, handName: 'Thirteen Wonders' }, null, { key: 'games_200', handName: null }, null, null,
    ]);
    expect(result.saved).toEqual([`legendary_${WONDERS}`, null, 'games_200', null, null]);
  });

  it('reads a player on automatic as saved null, and a new player as five empty slots', async () => {
    admin();
    const result = await getMyBadges();
    expect(result).toEqual({
      status: 'ok', earned: [], handCatalogue: [], saved: null,
      displayed: [null, null, null, null, null], progress: { gamesPlayed: 0, bestTotal: 0 },
    });
  });

  it('keeps a negative best total as returned', async () => {
    admin({ rpc: { badge_progress: { data: { games_played: 3, best_total: -40 }, error: null } } });
    const result = await getMyBadges();
    if (result.status !== 'ok') throw new Error(`expected ok, got ${result.status}`);
    expect(result.progress).toEqual({ gamesPlayed: 3, bestTotal: -40 });
  });

  it('reads only the signed-in player', async () => {
    const client = everything();
    await getMyBadges();
    expect(client.rpc).toHaveBeenCalledWith('player_badges', { p_player_ids: [USER] });
    expect(client.rpc).toHaveBeenCalledWith('displayed_badges', { p_player_ids: [USER] });
    expect(client.rpc).toHaveBeenCalledWith('badge_progress', { p_player_id: USER });
  });

  it('reports an expired session', async () => {
    signedInAs(null);
    const client = admin();
    expect(await getMyBadges()).toEqual({ status: 'expired' });
    expect(client.rpc).not.toHaveBeenCalled();
  });

  it.each(['player_badges', 'displayed_badges', 'badge_progress'])('fails when %s fails', async (name) => {
    admin({ rpc: { [name]: { data: null, error: { message: 'boom' } } } });
    expect(await getMyBadges()).toEqual({ status: 'failed' });
    expect(console.error).toHaveBeenCalledWith('[badges]', 'boom');
  });

  it.each(['player_badge_slots', 'notable_hands'])('fails when the %s read fails', async (table) => {
    admin({ tables: { [table]: { data: null, error: { message: 'boom' } } } });
    expect(await getMyBadges()).toEqual({ status: 'failed' });
  });
});

describe('getMatchBadges', () => {
  const GAME = '44444444-4444-4444-4444-444444444444';
  const OTHER = '55555555-5555-5555-5555-555555555555';

  it('groups the match badges by player, each in catalogue order', async () => {
    const client = admin({
      rpc: {
        match_badges: {
          data: [
            { player_id: USER, badge_key: 'winnings_1000', hand_name: null },
            { player_id: OTHER, badge_key: `legendary_${WONDERS}`, hand_name: 'Thirteen Wonders' },
            { player_id: USER, badge_key: 'games_100', hand_name: null },
          ],
          error: null,
        },
      },
    });
    expect(await getMatchBadges(GAME)).toEqual({
      status: 'ok',
      byPlayer: {
        [USER]: [{ key: 'games_100', handName: null }, { key: 'winnings_1000', handName: null }],
        [OTHER]: [{ key: `legendary_${WONDERS}`, handName: 'Thirteen Wonders' }],
      },
    });
    expect(client.rpc).toHaveBeenCalledWith('match_badges', { p_game_id: GAME });
  });

  it('answers an empty map when nobody earned anything', async () => {
    admin({ rpc: { match_badges: { data: [], error: null } } });
    expect(await getMatchBadges(GAME)).toEqual({ status: 'ok', byPlayer: {} });
  });

  it('reports an expired session without touching the database', async () => {
    signedInAs(null);
    const client = admin();
    expect(await getMatchBadges(GAME)).toEqual({ status: 'expired' });
    expect(client.rpc).not.toHaveBeenCalled();
  });

  it('reports a database error as a failure', async () => {
    admin({ rpc: { match_badges: { data: null, error: { message: 'boom' } } } });
    expect(await getMatchBadges(GAME)).toEqual({ status: 'failed' });
    expect(console.error).toHaveBeenCalledWith('[badges]', 'boom');
  });

  it('reports a thrown error as a failure', async () => {
    mocks.createAdminClient.mockImplementation(() => { throw new Error('no env'); });
    expect(await getMatchBadges(GAME)).toEqual({ status: 'failed' });
  });
});
