import { describe, it, expect, vi, afterEach, beforeEach } from 'vitest';
import { render, screen, cleanup, within } from '@testing-library/react';
import Link from 'next/link';
import { academicYearLabel, academicYearOf } from '../../src/lib/academic-year';
import Home from '../../src/app/page';
import { GameSwitch } from '../../src/components/GameSwitch';
import { HousePromptProvider } from '../../src/components/HousePromptProvider';

/**
 * The signed-in half of `/` is unreachable headlessly — sign-in is Google OAuth, so curl only
 * ever sees the signed-out branch. These tests stand in for that: they drive the page function
 * directly with a stubbed server client and assert the three tabs, shared URL state, query
 * routing, and the carried directive that a query error must not read as "nobody has played".
 */
const db = vi.hoisted(() => ({
  user: null as { id: string } | null,
  result: { data: null as Record<string, unknown>[] | null, error: null as { message: string } | null },
  rpcResult: { data: null as Record<string, unknown>[] | null, error: null as { message: string } | null },
  house: { data: null as { house: string | null } | null, error: null as { message: string } | null },
  // Every sort key with its direction, and the slice of rows asked for, are recorded alongside the
  // table rather than dropped: a recorder that ignores them would stay green with the board ranked
  // worst-player-first, or with every sheet quietly reading the same fifty rows. The direction is
  // the product, and so is which sheet.
  // The equality filters are recorded too. Which GAME a board was narrowed to is one of them, and
  // a recorder that dropped it would stay green with both ladders ranked as one.
  queries: [] as {
    table: string; filters: Record<string, unknown>; order: [string, boolean | undefined][]; from: number; to: number;
  }[],
  yearReads: [] as Record<string, unknown>[],
  tableReads: [] as { table: string; columns: string }[],
  rpcCalls: [] as { name: string; args: Record<string, unknown>; from?: number; to?: number }[],
  // What was laid ON TOP of a database function's answer: the house it was narrowed to, and the
  // column it was sorted by. Kept apart from `rpcCalls` so the question asked of the function and
  // what was done with its answer can each be asserted on their own.
  rpcFilters: [] as { name: string; column: string; value: unknown }[],
  rpcOrders: [] as { name: string; column: string; ascending: boolean | undefined }[],
  profileReads: [] as string[],
  years: [] as number[],
  yearsError: null as { message: string } | null,
  notableHands: [] as { id: string; name: string; local_name: string | null; rarity: string }[],
  notableHandsError: null as { message: string } | null,
  // Badges are read by their own database function. Recorded apart from `rpcCalls` so the many
  // assertions about which BOARD function was asked stay exact, and so a test can say the badge
  // read never happened at all.
  badgeCalls: [] as Record<string, unknown>[],
  badgeResult: { data: [] as Record<string, unknown>[] | null, error: null as { message: string } | null },
  badgeRejects: false,
  // How many times a board function's request actually ran. A Postgrest builder runs again on
  // every `.then`, so a page that awaited the same builder twice would read the board twice.
  rpcExecutions: [] as string[],
}));

vi.mock('../../src/lib/actions/house', () => ({ chooseHouse: vi.fn() }));
vi.mock('next/navigation', () => ({ useRouter: () => ({ refresh: vi.fn() }) }));

vi.mock('../../src/lib/supabase/server', () => ({
  createServerSupabase: async () => ({
    auth: { getUser: async () => ({ data: { user: db.user } }) },
  }),
}));

// Four shapes now share one client: a board view read ends at .range(), the profile read ends at
// .maybeSingle(), the two catalogue reads are awaited straight off .select(), and Pts per game is
// a database function call rather than a table read at all. Each is recorded separately so a test
// can assert that one happened and another did not — that is how the boards stay apart.
vi.mock('../../src/lib/supabase/admin', () => ({
  createAdminClient: () => ({
    // A database function call is a builder, not a bare promise: the function itself applies no
    // limit, so the slice of rows the page asks for is what keeps a board from being downloaded
    // whole. It is recorded ON the call for the same reason `db.queries` records its own -- a
    // recorder that dropped it would stay green with the slice silently removed.
    rpc: (name: string, args: Record<string, unknown>) => {
      if (name === 'displayed_badges') {
        db.badgeCalls.push(args);
        return {
          then: (res: (v: unknown) => unknown, rej?: (e: unknown) => unknown) =>
            (db.badgeRejects ? Promise.reject(new Error('fetch failed')) : Promise.resolve(db.badgeResult)).then(res, rej),
        };
      }
      const call: { name: string; args: Record<string, unknown>; from?: number; to?: number } = { name, args };
      db.rpcCalls.push(call);
      const builder = {
        eq: (column: string, value: string) => { db.rpcFilters.push({ name, column, value }); return builder; },
        is: (column: string, value: null) => { db.rpcFilters.push({ name, column, value }); return builder; },
        order: (column: string, opts?: { ascending?: boolean }) => {
          db.rpcOrders.push({ name, column, ascending: opts?.ascending });
          return builder;
        },
        range: (from: number, to: number) => { call.from = from; call.to = to; return builder; },
        then: (res: (v: unknown) => unknown, rej?: (e: unknown) => unknown) => {
          db.rpcExecutions.push(name);
          return Promise.resolve(db.rpcResult).then(res, rej);
        },
      };
      return builder;
    },
    from: (table: string) => {
      const query: Record<string, unknown> = {};
      const order: [string, boolean | undefined][] = [];
      const filters: Record<string, unknown> = {};
      // The year list is awaited straight off .select().eq(), with no .range() to end the chain,
      // so that shape needs its own thenable rather than the shared query object.
      query.select = (columns = '*') => {
        db.tableReads.push({ table, columns });
        if (table === 'academic_years_by_variant') {
          const yearFilters: Record<string, unknown> = {};
          const years = {
            eq: (column: string, value: unknown) => { yearFilters[column] = value; return years; },
            then: (res: (v: unknown) => unknown, rej?: (e: unknown) => unknown) => {
              db.yearReads.push(yearFilters);
              return Promise.resolve(
                db.yearsError
                  ? { data: null, error: db.yearsError }
                  : { data: db.years.map((y) => ({ academic_year: y })), error: null },
              ).then(res, rej);
            },
          };
          return years;
        }
        if (table === 'notable_hands') {
          return {
            then: (res: (v: unknown) => unknown, rej?: (e: unknown) => unknown) =>
              Promise.resolve(
                db.notableHandsError
                  ? { data: null, error: db.notableHandsError }
                  : { data: db.notableHands, error: null },
              ).then(res, rej),
          };
        }
        return query;
      };
      query.eq = (column: string, value: unknown) => { filters[column] = value; return query; };
      query.is = (column: string, value: null) => { filters[column] = value; return query; };
      query.order = (column: string, opts?: { ascending?: boolean }) => {
        order.push([column, opts?.ascending]);
        return query;
      };
      query.range = async (from: number, to: number) => {
        db.queries.push({ table, filters, order, from, to });
        return db.result;
      };
      query.maybeSingle = async () => {
        db.profileReads.push(table);
        return db.house;
      };
      return query;
    },
  }),
}));

const thisYear = academicYearOf(new Date());

/**
 * The twelve seeded hand types, in migration 0001's insertion order. The IDs deliberately do not
 * sort like the names, so nothing here can pass by accident on an implementation that confused
 * the two orders.
 */
const CATALOGUE = [
  { id: 'h1', name: 'Thirteen Wonders', local_name: '十三幺', rarity: 'legendary' },
  { id: 'h2', name: 'Heavenly Hand', local_name: '天糊', rarity: 'legendary' },
  { id: 'h3', name: 'Earthly Hand', local_name: '地糊', rarity: 'legendary' },
  { id: 'h4', name: 'Great Winds', local_name: '大四喜', rarity: 'legendary' },
  { id: 'h5', name: 'Big Three Dragons', local_name: '大三元', rarity: 'rare' },
  { id: 'h6', name: 'Small Three Dragons', local_name: '小三元', rarity: 'rare' },
  { id: 'h7', name: 'All Pungs', local_name: '碰碰胡', rarity: 'uncommon' },
  { id: 'h8', name: 'Pure Suit', local_name: '清一色', rarity: 'rare' },
  { id: 'h9', name: 'Mixed Suit', local_name: '混一色', rarity: 'uncommon' },
  { id: 'h10', name: 'Kong on Kong', local_name: '杠上开花', rarity: 'rare' },
  { id: 'h11', name: 'Robbing the Kong', local_name: '抢杠', rarity: 'rare' },
  { id: 'h12', name: 'Last Tile Catch', local_name: '海底捞月', rarity: 'rare' },
];

const label = (id: string) => CATALOGUE.find((hand) => hand.id === id)!;

/** One row exactly as `notable_wins_board` returns it: one physical win, however many labels. */
const win = (claimId: string, winner: string, wonAt: string, handIds: string[]) => ({
  claim_id: claimId,
  player_id: `p-${claimId}`,
  display_name: winner,
  house: null,
  created_at: wonAt,
  hand_types: handIds.map(label),
  total_label_count: handIds.length,
  selected_match_count: 0,
});

/**
 * Total score's whole sort, in order. Points decide the ranking; name then ID only break ties,
 * and they have to be there: two players level on points otherwise have no fixed order, so one of
 * them could land on both sheets, or on neither, as the board is paged.
 */
const TOTAL_SCORE_ORDER: [string, boolean][] = [['total_points', false], ['display_name', true], ['id', true]];

/** `count` Total score rows, best first, named so a test can say which rank it is looking at. */
const players = (count: number) => Array.from({ length: count }, (_, i) => ({
  id: `p${i + 1}`, display_name: `Player ${i + 1}`, total_points: 1000 - i, games_played: 3, house: null,
}));

const renderHome = async (
  board?: string | string[],
  year?: string | string[],
  hand?: string | string[],
  page?: string | string[],
  game?: string | string[],
  house?: string | string[],
) => render(
  <HousePromptProvider>
    {await Home({ searchParams: Promise.resolve({
      ...(board ? { board } : {}),
      ...(year ? { year } : {}),
      ...(hand ? { hand } : {}),
      ...(page ? { page } : {}),
      ...(game ? { game } : {}),
      ...(house ? { house } : {}),
    }) })}
  </HousePromptProvider>,
);

afterEach(cleanup);
beforeEach(() => {
  db.user = { id: 'u1' };
  db.result = { data: [], error: null };
  db.rpcResult = { data: [], error: null };
  db.house = { data: { house: null }, error: null };
  db.queries = [];
  db.yearReads = [];
  db.tableReads = [];
  db.rpcCalls = [];
  db.rpcFilters = [];
  db.rpcOrders = [];
  db.profileReads = [];
  db.years = [];
  db.yearsError = null;
  db.notableHands = [];
  db.notableHandsError = null;
  db.badgeCalls = [];
  db.badgeResult = { data: [], error: null };
  db.badgeRejects = false;
  db.rpcExecutions = [];
});

/**
 * `prefetch` never reaches the HTML -- it is an instruction to Next's router, not an attribute
 * the browser sees. So this walks the element tree the page function actually returns, rather
 * than asserting on markup that could never carry it, or on a stand-in Link that would only
 * prove the stand-in works.
 */
function findLinks(node: unknown, found: Record<string, unknown>[] = []): Record<string, unknown>[] {
  if (Array.isArray(node)) { node.forEach((n) => findLinks(n, found)); return found; }
  if (!node || typeof node !== 'object') return found;
  const el = node as { type?: unknown; props?: Record<string, unknown> };
  if (!el.props) return found;
  if (el.type === Link) found.push(el.props);
  findLinks(el.props.children, found);
  return found;
}

describe('boards home', () => {
  // It leads to a page about your own account, so offering it signed out leads only to a wall.
  it('offers account settings to a signed-in player', async () => {
    db.user = { id: 'u1' };
    await renderHome();
    expect(screen.getByRole('link', { name: 'Account settings' })).toBeDefined();
  });

  it('does not offer account settings to a signed-out visitor', async () => {
    db.user = null;
    await renderHome();
    expect(screen.queryByRole('link', { name: 'Account settings' })).toBeNull();
  });

  /**
   * Spec §4.1. The default is the CURRENT academic year, EXCEPT while that year is still empty.
   * Without the fallback, RVMJ greets everyone with "No finished games yet" on the first morning
   * of every new academic year: a board that looks like it has lost its whole history, on the
   * night the group most wants to play.
   *
   * The current year is whatever academicYearOf says it is today, so these tests derive it
   * rather than hard-coding 2026, which would start failing in August 2027.
   */
  it('opens on the current academic year once it has games', async () => {
    db.years = [thisYear];
    await renderHome();
    expect(screen.getByRole('link', { name: academicYearLabel(thisYear) }).getAttribute('aria-current')).toBe('page');
  });

  it('falls back to all time while the current year is still empty', async () => {
    db.years = [thisYear - 1];
    await renderHome();
    expect(screen.getByRole('link', { name: 'All time' }).getAttribute('aria-current')).toBe('page');
  });

  it('honours an explicit all-time request', async () => {
    db.years = [thisYear];
    await renderHome(undefined, 'all');
    expect(screen.getByRole('link', { name: 'All time' }).getAttribute('aria-current')).toBe('page');
  });

  it('treats a malformed year as absent rather than erroring', async () => {
    db.years = [thisYear];
    await renderHome(undefined, 'not-a-year');
    expect(screen.getByRole('link', { name: academicYearLabel(thisYear) }).getAttribute('aria-current')).toBe('page');
  });

  it('ignores a well-formed year that has no games', async () => {
    db.years = [thisYear];
    await renderHome(undefined, '2021');
    expect(screen.getByRole('link', { name: academicYearLabel(thisYear) }).getAttribute('aria-current')).toBe('page');
  });

  it('reads the per-year board for a year and the all-time board for all time', async () => {
    db.years = [thisYear];
    await renderHome(undefined, 'all');
    expect(db.queries.map((q) => q.table)).toContain('total_score_board');

    db.queries = [];
    await renderHome(undefined, String(thisYear));
    expect(db.queries.map((q) => q.table)).toContain('total_score_board_by_year');
  });

  // A failed read of the year list must not read as "no years exist".
  it('still renders the board when the year list cannot be read', async () => {
    db.yearsError = { message: 'boom' };
    await renderHome();
    expect(screen.queryByRole('navigation', { name: 'Academic year' })).toBeNull();
    expect(screen.getByRole('navigation', { name: 'Leaderboard' })).toBeDefined();
  });

  /**
   * One period selector now governs all three boards, so the row must appear under every tab.
   * Previously it belonged to the points board alone; a board that quietly dropped the row would
   * strand a player on a year they could no longer see or change.
   */
  it('shows the same year row on every board', async () => {
    db.years = [thisYear];
    for (const board of ['lifetime', 'form', 'skill']) {
      cleanup();
      await renderHome(board);
      expect(screen.getByRole('navigation', { name: 'Academic year' })).toBeDefined();
      expect(screen.getByRole('link', { name: academicYearLabel(thisYear) }).getAttribute('aria-current')).toBe('page');
    }
  });

  /**
   * Measured before this was added, on a local production build with no network latency at all:
   * a board tab switch took a median 65ms and ranged 23-161ms. With the full route prefetched it
   * was a median 15ms, ranging 14-27ms. The collapsed RANGE is the point -- a control that is
   * usually quick and occasionally slow reads as broken, and a phone adds mobile latency to every
   * one of those numbers but not to a payload already sitting in the browser.
   *
   * Next only prefetches a dynamic route's contents when told to. This page reads cookies to know
   * who is signed in, so it is classified dynamic and the default fetches an empty frame.
   */
  it('prefetches the other board tabs so a switch does not wait on the server', async () => {
    const boardLinks = findLinks(await Home({ searchParams: Promise.resolve({}) }))
      .filter((props) => String(props.href).startsWith('/?board='));

    expect(boardLinks.map((p) => p.href))
      .toEqual(['/?board=lifetime&year=all', '/?board=form&year=all', '/?board=skill&year=all']);
    for (const props of boardLinks) expect(props.prefetch).toBe(true);
  });

  /**
   * The other half of the mid-match Back fix. Three in-match buttons now carry their game so
   * the rules page can return a player to it; this one must keep carrying nothing, or a reader
   * who opened the rules from the leaderboard would be sent into somebody's game on the way out.
   * Asserted here rather than trusted, because the in-match change is the kind that gets applied
   * to "all the House rules links" by the next person to touch them.
   */
  it('leaves the leaderboard house rules link carrying no game', async () => {
    await renderHome();
    expect(screen.getByRole('link', { name: 'House rules' }).getAttribute('href')).toBe('/chips');
  });

  it('signed out: shows the public leaderboard and keeps play behind sign-in', async () => {
    db.user = null;
    db.result = {
      data: [{ id: 'p1', display_name: 'Ah Seng', total_points: 32, games_played: 3 }],
      error: null,
    };
    await renderHome();
    expect(screen.getByText('Sign in to join a table. To play, tap your seat at the table.')).toBeTruthy();
    expect(screen.getByRole('link', { name: 'Sign in' })).toBeTruthy();
    expect(screen.getByRole('link', { name: 'Total score' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('link', { name: 'Notable wins' })).toBeTruthy();
    expect(screen.getByRole('link', { name: 'House rules' })).toBeTruthy();
    expect(screen.getByText('Ah Seng')).toBeTruthy();
    expect(db.queries).toEqual([
      { table: 'total_score_board', filters: { variant: 'regular' }, order: TOTAL_SCORE_ORDER, from: 0, to: 50 },
    ]);
  });

  it('Total score is the default board and reads the regular ladder by total_points', async () => {
    await renderHome('bogus');
    // Descending points is load-bearing — flipped, the board would rank the worst player first.
    expect(db.queries).toEqual([
      { table: 'total_score_board', filters: { variant: 'regular' }, order: TOTAL_SCORE_ORDER, from: 0, to: 50 },
    ]);
  });

  it('marks the selected board and keeps signed score semantics', async () => {
    db.result = {
      data: [
        { id: 'p1', display_name: 'Ah Seng', total_points: 32, games_played: 3 },
        { id: 'p2', display_name: 'Bryan', total_points: -32, games_played: 3 },
      ],
      error: null,
    };
    await renderHome('lifetime');
    expect(screen.getByRole('link', { name: 'Total score' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByText('+32')).toBeDefined();
    expect(screen.getByText('-32')).toBeDefined();
    expect(screen.getAllByText('3 games')).toHaveLength(2);
  });

  /**
   * Carried directive 1 in its new form. Notable wins is no longer a player aggregate joined to
   * the ended-game history, so it reads NO board view at all: a signed-out visitor sees the same
   * ranked wins the ranking function returns, whether or not those winners appear on Total score.
   */
  it('signed-out Notable wins renders the ranking function, reading no board view', async () => {
    db.user = null;
    db.rpcResult = { data: [win('c1', 'Ah Huat', '2026-08-27T17:30:00Z', ['h7', 'h8'])], error: null };
    await renderHome('skill');

    expect(db.queries).toEqual([]);
    expect(screen.getByText('Ah Huat')).toBeTruthy();
    expect(screen.getByText('All Pungs')).toBeTruthy();
    expect(screen.getByText('Pure Suit')).toBeTruthy();
  });

  it('offers the hand gallery from the Skill board', async () => {
    await renderHome('skill');

    const gallery = screen.getByRole('link', { name: 'View hand gallery' });
    expect(gallery.getAttribute('href')).toBe('/hands?year=all');
  });

  it('does not offer the hand gallery as a top-level action', async () => {
    await renderHome('lifetime');

    const handLinks = screen.queryAllByRole('link')
      .filter((link) => link.getAttribute('href')?.startsWith('/hands'));
    expect(handLinks).toHaveLength(0);
  });

  it('empty boards say something true for the board being shown', async () => {
    await renderHome();
    expect(screen.getByText('No finished games yet.')).toBeTruthy();
    cleanup();
    // Pts per game is averaged from the same finished games, so it says the same thing.
    await renderHome('form');
    expect(screen.getByText('No finished games yet.')).toBeTruthy();
    cleanup();
    // Notable wins ranks individual WINS, so an empty board is about wins, not about players.
    await renderHome('skill');
    expect(screen.getByText('No notable wins yet.')).toBeTruthy();
  });

  /**
   * Carried directive 3: a failed read must not render as an empty board.
   *
   * Spec §15 gives ONE unqualified sentence for a failed board, and Notable wins will reuse it,
   * so Total score no longer names itself. The apostrophe asserted here is the curly U+2019 the
   * rest of the app's copy uses; a straight quote would be a visible typographic regression.
   */
  it('a query error reads as a failure, not as an empty board', async () => {
    db.result = { data: null, error: { message: 'permission denied for table players' } };
    await renderHome();
    expect(screen.getByText('Couldn’t load this board')).toBeTruthy();
    expect(screen.queryByText('No finished games yet.')).toBeNull();
  });

  it('offers the house action to a signed-in player who has not chosen', async () => {
    await renderHome();

    expect(screen.getByRole('button', { name: 'Choose your house' })).toBeTruthy();
    expect(db.profileReads).toEqual(['players']);
  });

  it('hides the house action once a house is set', async () => {
    db.house = { data: { house: 'rusa' }, error: null };
    await renderHome();

    expect(screen.queryByRole('button', { name: 'Choose your house' })).toBeNull();
  });

  it('never offers the house action to a signed-out visitor, and reads no profile', async () => {
    db.user = null;
    await renderHome();

    expect(screen.queryByRole('button', { name: 'Choose your house' })).toBeNull();
    expect(db.profileReads).toEqual([]);
  });

  // A failed read is not evidence that the player has no house, so the action stays hidden and
  // the board still renders. The next successful read offers the route back in.
  it('hides the action when the profile read fails, without breaking the page', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.house = { data: null, error: { message: 'permission denied for table players' } };
    await renderHome();

    expect(screen.queryByRole('button', { name: 'Choose your house' })).toBeNull();
    expect(screen.getByText('No finished games yet.')).toBeTruthy();
    consoleError.mockRestore();
  });

  it('paints a house row and leaves a house-less one neutral', async () => {
    db.result = {
      data: [
        { id: 'p1', display_name: 'Ah Seng', total_points: 32, games_played: 3, house: 'rusa' },
        { id: 'p2', display_name: 'Bryan', total_points: -32, games_played: 3, house: null },
      ],
      error: null,
    };
    await renderHome('lifetime');

    const [first, second] = screen.getAllByRole('listitem');
    expect(first.style.backgroundColor).toBe('rgb(47, 100, 79)');
    expect(first.style.color).toBe('rgb(255, 253, 248)');
    // Read off the row itself: the house filter above the board names every house too.
    expect(first.textContent).toContain('Rusa');
    expect(second.style.backgroundColor).toBe('');
    expect(screen.getByText('No house yet')).toBeTruthy();
    // Signed scores still read correctly on both kinds of row.
    expect(screen.getByText('+32')).toBeTruthy();
    expect(screen.getByText('-32')).toBeTruthy();
  });

  it('ignores a house value the catalogue does not recognise', async () => {
    db.result = {
      data: [{ id: 'p1', display_name: 'Ah Seng', total_points: 1, games_played: 1, house: 'gryffindor' }],
      error: null,
    };
    await renderHome('lifetime');

    expect(screen.getByRole('listitem').style.backgroundColor).toBe('');
    expect(screen.getByText('No house yet')).toBeTruthy();
  });

  it('still reads no board view for Pts per game and still offers no scorekeeper', async () => {
    db.house = { data: { house: 'rusa' }, error: null };
    await renderHome('form');

    // The average comes from a database function, so no view is read for this board at all.
    expect(db.queries).toEqual([]);
    expect(screen.queryByRole('button', { name: /scorekeeper/i })).toBeNull();
  });

  /**
   * The three tabs keep their route keys — `lifetime`, `form`, `skill` — so every bookmark and
   * shared link written before this release still opens the board it named. Only what a player
   * READS changed. Both halves are asserted together because renaming a tab by renaming its key
   * is exactly the shortcut that would break those links.
   */
  it('shows the exact tab labels without renaming the routes behind them', async () => {
    await renderHome();

    expect(screen.getByRole('link', { name: 'Total score' }).getAttribute('href')).toBe('/?board=lifetime&year=all');
    expect(screen.getByRole('link', { name: 'Pts per game' }).getAttribute('href')).toBe('/?board=form&year=all');
    expect(screen.getByRole('link', { name: 'Notable wins' }).getAttribute('href')).toBe('/?board=skill&year=all');
    for (const gone of ['Lifetime', 'Form', 'Skill']) {
      expect(screen.queryByRole('link', { name: gone })).toBeNull();
    }
  });

  /**
   * A player filters Notable wins by hand type, glances at Total score, and comes back. The two
   * point boards ignore the filter values, but they must still carry them, or the trip back
   * silently clears the selection. Unknown IDs are dropped against the real catalogue so a
   * hand-typed address cannot park junk in every link on the page.
   */
  it('carries the chosen year and valid hand filters through every tab and pill', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    await renderHome('form', String(thisYear), ['h2', 'not-a-hand', 'h1']);

    const carried = `year=${thisYear}&hand=h1&hand=h2`;
    expect(screen.getByRole('link', { name: 'Total score' }).getAttribute('href')).toBe(`/?board=lifetime&${carried}`);
    expect(screen.getByRole('link', { name: 'Pts per game' }).getAttribute('href')).toBe(`/?board=form&${carried}`);
    expect(screen.getByRole('link', { name: 'Notable wins' }).getAttribute('href')).toBe(`/?board=skill&${carried}`);
    // Changing the year keeps the board and the filters; it only moves the period.
    expect(screen.getByRole('link', { name: 'All time' }).getAttribute('href'))
      .toBe('/?board=form&year=all&hand=h1&hand=h2');
  });

  /**
   * The catalogue is read on every board for the check above, not only on the board that uses it.
   *
   * The columns are pinned because the filter panel renders the catalogue itself: it groups by
   * `rarity` and shows `local_name` beside each English name, so a read narrowed back to
   * `id, name` would still validate URL filters correctly while quietly emptying the panel.
   */
  it('reads the hand catalogue on every board', async () => {
    for (const board of ['lifetime', 'form', 'skill']) {
      cleanup();
      db.tableReads = [];
      await renderHome(board);
      expect(db.tableReads.filter((read) => read.table === 'notable_hands'))
        .toEqual([{ table: 'notable_hands', columns: 'id, name, local_name, rarity' }]);
    }
  });

  // Same fail-soft posture as the year list: an unreadable catalogue costs the filters, not the page.
  it('drops hand filters rather than the page when the catalogue cannot be read', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.notableHandsError = { message: 'boom' };
    await renderHome('skill', 'all', 'h1');

    expect(screen.getByRole('link', { name: 'Notable wins' }).getAttribute('href')).toBe('/?board=skill&year=all');
    expect(screen.getByRole('navigation', { name: 'Leaderboard' })).toBeDefined();
    consoleError.mockRestore();
  });

  /**
   * `hand` is the one parameter meant to repeat. A repeated `year` is malformed, so it falls to
   * the default period rather than one of the two values guessing which the player meant.
   */
  it('falls back to the default year when the year parameter is repeated', async () => {
    db.years = [thisYear, thisYear - 1];
    await renderHome(undefined, [String(thisYear - 1), String(thisYear)]);

    expect(screen.getByRole('link', { name: academicYearLabel(thisYear) }).getAttribute('aria-current')).toBe('page');
  });

  /**
   * The 20-game window and the year boundary both live inside the database function, so the page
   * passes exactly one thing: which period. `null` is All time — it removes the year boundary and
   * nothing else. Asserting the argument is the only way to catch the two swapped.
   */
  it('asks for the whole history on all time and one year on a year', async () => {
    db.years = [thisYear];
    await renderHome('form', 'all');
    expect(db.rpcCalls).toEqual([{ name: 'points_per_game_board', args: { p_academic_year: null, p_variant: 'regular' }, from: 0, to: 50 }]);

    cleanup();
    db.rpcCalls = [];
    await renderHome('form', String(thisYear));
    expect(db.rpcCalls).toEqual([{ name: 'points_per_game_board', args: { p_academic_year: thisYear, p_variant: 'regular' }, from: 0, to: 50 }]);
  });

  // Total score is a view and must never reach for a database function.
  it('calls no database function from Total score', async () => {
    await renderHome('lifetime');
    expect(db.rpcCalls).toEqual([]);
  });

  /**
   * The fixture is deliberately NOT in average order. The database already ranks these rows —
   * highest average first, then more games, then name, then ID — and the page must render that
   * order as given. A page that re-sorted by average would put Ah Seng first and fail here.
   */
  it('renders Pts per game in the order the database returned', async () => {
    db.rpcResult = {
      data: [
        { id: 'p2', display_name: 'Bryan', house: null, avg_points: 0, games_counted: 19 },
        { id: 'p1', display_name: 'Ah Seng', house: null, avg_points: 8.5, games_counted: 20 },
        { id: 'p3', display_name: 'Ah Huat', house: null, avg_points: -3.2, games_counted: 1 },
      ],
      error: null,
    };
    await renderHome('form');

    const names = screen.getAllByRole('listitem').map((row) => row.querySelector('p')?.textContent);
    expect(names).toEqual(['Bryan', 'Ah Seng', 'Ah Huat']);
  });

  /**
   * Spec §7.1. Under twenty the row says how many games it actually averaged, so a two-game
   * average is not mistaken for a settled one. At twenty it says which twenty instead, because
   * the count stops moving there while the games behind it keep changing.
   */
  it('says how many games each average counted, and names the window at twenty', async () => {
    db.rpcResult = {
      data: [
        { id: 'p1', display_name: 'Ah Seng', house: null, avg_points: 8.5, games_counted: 20 },
        { id: 'p2', display_name: 'Bryan', house: null, avg_points: 0, games_counted: 19 },
        { id: 'p3', display_name: 'Ah Huat', house: null, avg_points: -3.2, games_counted: 1 },
      ],
      error: null,
    };
    await renderHome('form');

    expect(screen.getByText('Latest 20 games')).toBeTruthy();
    expect(screen.getByText('19 games counted')).toBeTruthy();
    expect(screen.getByText('1 game counted')).toBeTruthy();
  });

  /**
   * Spec §7.1. One decimal, sign kept, zero neutral. The colour is asserted with the number
   * because they are computed from the same formatted string on purpose: a raw -0.04 that reads
   * as `0.0` must not also be painted as a loss.
   */
  it('shows signed one-decimal averages painted to match what they say', async () => {
    db.rpcResult = {
      data: [
        { id: 'p1', display_name: 'Ah Seng', house: null, avg_points: 8.54, games_counted: 4 },
        { id: 'p2', display_name: 'Bryan', house: null, avg_points: -0.04, games_counted: 4 },
        { id: 'p3', display_name: 'Ah Huat', house: null, avg_points: -3.2, games_counted: 4 },
      ],
      error: null,
    };
    await renderHome('form');

    expect(screen.getByText('+8.5').className).toContain('text-gain');
    expect(screen.getByText('0.0').className).toContain('text-muted');
    expect(screen.getByText('-3.2').className).toContain('text-coral');
  });

  // The board failed; it did not find that nobody has played.
  it('a failed Pts per game read reads as a failure, not as an empty board', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.rpcResult = { data: null, error: { message: 'permission denied for function' } };
    await renderHome('form');

    expect(screen.getByText('Couldn’t load this board')).toBeTruthy();
    expect(screen.queryByText('No finished games yet.')).toBeNull();
    consoleError.mockRestore();
  });

  /**
   * Bryan's explicit directive: the interface never explains app mode. The old Form tab was a
   * placeholder that did exactly that ("Chip mode is the only live mode right now"), and it is
   * gone along with the board it excused. Checked on every tab, because the sentence only had to
   * survive on one of them to reach a player.
   */
  it('explains nothing about app mode on any board', async () => {
    for (const board of ['lifetime', 'form', 'skill']) {
      cleanup();
      const { container } = await renderHome(board);
      expect(container.textContent).not.toMatch(/app mode/i);
      expect(container.textContent).not.toMatch(/chip mode/i);
      expect(container.textContent).not.toMatch(/per-hand games/i);
    }
  });
});

/**
 * Notable wins stopped being a player aggregate. It ranks individual winning hands through one
 * database function, and the URL — board, year, and every checked hand type — is the whole of
 * its state. These cover the seam between the two: what the page sends, and what it does with
 * what comes back.
 */
describe('notable wins ranking', () => {
  it('sends only the valid unique hand IDs, dropping repeats and junk', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all', ['h7', 'not-a-hand', 'h7', 'h1', '../../etc/passwd']);

    expect(db.rpcCalls).toEqual([
      { name: 'notable_wins_board', args: { p_academic_year: null, p_hand_ids: ['h1', 'h7'], p_variant: 'regular' }, from: 0, to: 50 },
    ]);
  });

  // No selection means every notable win, not an error and not a board that refuses to load.
  it('sends an empty filter set when nothing is selected', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all');

    expect(db.rpcCalls).toEqual([
      { name: 'notable_wins_board', args: { p_academic_year: null, p_hand_ids: [], p_variant: 'regular' }, from: 0, to: 50 },
    ]);
  });

  /**
   * The year pills sit on this board too, so the period has to reach the RANKING and not only
   * the pill that claims to be selected. A board that highlighted a year it did not apply would
   * be worse than one with no year row at all.
   */
  it('applies the selected academic year to the ranking, not just to the pills', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    await renderHome('skill', String(thisYear));

    expect(db.rpcCalls).toEqual([
      { name: 'notable_wins_board', args: { p_academic_year: thisYear, p_hand_ids: [], p_variant: 'regular' }, from: 0, to: 50 },
    ]);
  });

  /**
   * All three boards, asserted together. None is ever read whole: each asks for one sheet of
   * fifty plus a single extra row, and that extra row is only there to say whether a next sheet
   * exists. All three tabs are prefetched on every home view, so a board that quietly lost its
   * slice would be downloaded in full by every visitor, including the ones who never open that
   * tab. Notable wins needs it most: it lists individual WINS rather than players, so it grows
   * with every notable hand ever logged rather than with the number of people playing.
   */
  it('reads one sheet of every board, plus the one row that says whether there is another', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('lifetime');
    expect(db.queries.map((query) => [query.from, query.to])).toEqual([[0, 50]]);

    cleanup();
    db.rpcCalls = [];
    await renderHome('form');
    expect(db.rpcCalls.map((call) => [call.from, call.to])).toEqual([[0, 50]]);

    cleanup();
    db.rpcCalls = [];
    await renderHome('skill');
    expect(db.rpcCalls.map((call) => [call.from, call.to])).toEqual([[0, 50]]);
  });

  /**
   * The fixture is deliberately in no order any local rule would produce: not by label count,
   * not by date, not by name. Match-any eligibility and match-count-first ranking live in the
   * database, and the page renders what it is handed.
   */
  it('sends several filters together and renders the order the ranking returned', async () => {
    db.notableHands = CATALOGUE;
    db.rpcResult = {
      data: [
        win('c3', 'Bryan', '2026-08-01T04:00:00Z', ['h7']),
        win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7', 'h8', 'h1']),
        win('c2', 'Ah Huat', '2026-08-20T04:00:00Z', ['h8', 'h9']),
      ],
      error: null,
    };
    await renderHome('skill', 'all', ['h8', 'h7']);

    expect(db.rpcCalls[0].args.p_hand_ids).toEqual(['h7', 'h8']);
    expect(screen.getAllByRole('listitem').map((row) => row.querySelector('p')?.textContent))
      .toEqual(['Bryan', 'Ah Seng', 'Ah Huat']);
  });

  /**
   * The whole point of the multi-label change: one physical win stays one win. Three labels must
   * not become three ranked rows, which would let one hand crowd out everybody else's.
   */
  it('renders one row per physical win, carrying every label', async () => {
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7', 'h8', 'h1'])], error: null };
    const { container } = await renderHome('skill');

    expect(screen.getAllByRole('listitem')).toHaveLength(1);
    expect([...screen.getByRole('group', { name: 'Hand types' }).children].map((chip) => chip.textContent))
      .toEqual(['All Pungs', 'Pure Suit', 'Thirteen Wonders']);
    expect(screen.getByText('3 labels')).toBeTruthy();
    // 17:30 UTC is 01:30 the next morning in Singapore, and the night belongs to where it was played.
    expect(screen.getByText('28 Aug 2026')).toBeTruthy();
    // The gallery stays the photo archive; the ranking never becomes a second one.
    expect(container.querySelector('img')).toBeNull();
  });

  it('offers the whole catalogue as a filter, with the current selection already checked', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    const { container } = await renderHome('skill', String(thisYear), 'h7');

    const panel = container.querySelector('form') as HTMLFormElement;
    expect(container.querySelectorAll('input[name="hand"]')).toHaveLength(12);
    const submitted = new FormData(panel);
    expect(submitted.get('board')).toBe('skill');
    expect(submitted.get('year')).toBe(String(thisYear));
    expect(submitted.getAll('hand')).toEqual(['h7']);
    expect(screen.getByRole('link', { name: 'Remove All Pungs' }).getAttribute('href'))
      .toBe(`/?board=skill&year=${thisYear}`);
  });

  it('offers the hand-type filter on no other board', async () => {
    for (const board of ['lifetime', 'form']) {
      cleanup();
      db.notableHands = CATALOGUE;
      await renderHome(board);
      expect(screen.queryByText('Filter hand types')).toBeNull();
    }
  });

  it('says a filtered board found nothing, rather than that nothing has been logged', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all', 'h7');

    expect(screen.getByText('No notable wins match these hand types.')).toBeTruthy();
    expect(screen.queryByText('No notable wins yet.')).toBeNull();
  });

  it('says an unfiltered board is empty, rather than blaming filters nobody set', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all');

    expect(screen.getByText('No notable wins yet.')).toBeTruthy();
    expect(screen.queryByText('No notable wins match these hand types.')).toBeNull();
  });

  it('a failed ranking read reads as a failure, not as an empty board', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.rpcResult = { data: null, error: { message: 'permission denied for function' } };
    await renderHome('skill');

    expect(screen.getByText('Couldn’t load this board')).toBeTruthy();
    expect(screen.queryByText('No notable wins yet.')).toBeNull();
    consoleError.mockRestore();
  });

  /**
   * A win whose labels cannot be read would render a label short — understating what somebody
   * did at the table, and sinking it in a ranking ordered by label count. That is a broken
   * board, so the board says so instead of showing a partial win beside whole ones.
   */
  it('fails the board when a win’s labels cannot be read', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.rpcResult = {
      data: [
        win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7']),
        { ...win('c2', 'Bryan', '2026-08-20T04:00:00Z', ['h8']), hand_types: 'not json' },
      ],
      error: null,
    };
    await renderHome('skill');

    expect(screen.getByText('Couldn’t load this board')).toBeTruthy();
    expect(screen.queryByText('Ah Seng')).toBeNull();
    consoleError.mockRestore();
  });

  /**
   * These parameters are RETURN STATE, not a gallery filter. Spec §11 still holds — the archive
   * shows every photographed win either way, which `tests/pages/hands-page.test.ts` pins — but
   * the gallery's own back arrow can now rebuild the exact standings view the player left instead
   * of dropping them on a bare Notable wins board with their period and filters gone.
   *
   * Asserted with a year and filters actually set, because a link that only carries them when
   * nothing is selected would prove nothing.
   */
  it('carries the current period and filters to the gallery as return state', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    await renderHome('skill', String(thisYear), ['h7', 'h8']);

    expect(screen.getByRole('link', { name: 'View hand gallery' }).getAttribute('href'))
      .toBe(`/hands?year=${thisYear}&hand=h7&hand=h8`);
  });

  /**
   * An unreadable catalogue leaves `knownHandIds` empty, so every URL filter is dropped and the
   * panel has nothing to draw. Rendering that as an ordinary empty selection would tell a player
   * their filters are off when the truth is that the app could not check them — so the board
   * keeps working, unfiltered, and says which part failed.
   */
  it('says the hand types failed rather than presenting an empty filter as no selection', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.notableHandsError = { message: 'boom' };
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7'])], error: null };
    const { container } = await renderHome('skill', 'all', 'h7');

    expect(screen.getByText('Couldn’t load hand types just now. Showing every notable win.')).toBeTruthy();
    expect(screen.queryByText('Filter hand types')).toBeNull();
    expect(container.querySelector('input[name="hand"]')).toBeNull();
    // The ranking itself is unaffected, so the board still shows the wins it could read.
    expect(screen.getByText('Ah Seng')).toBeTruthy();
    consoleError.mockRestore();
  });
});

describe('opening a ranked win', () => {
  /**
   * The tap has to carry the board with it. Without the period and the filters in the link, the
   * win page's back arrow returns the player to a reset board — which reads as the app having
   * thrown their selection away rather than as leaving a page.
   */
  it('links each ranked win to its own page, carrying the period and the filters', async () => {
    db.years = [2026];
    db.notableHands = [{ id: 'h8', name: 'Pure Suit', local_name: '清一色', rarity: 'rare' }];
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h8'])], error: null };

    await renderHome('skill', '2026', 'h8');

    expect(screen.getByRole('link', { name: /Ah Seng/ }).getAttribute('href'))
      .toBe('/hands/c1?year=2026&hand=h8');
  });

  it('carries an all-time board with no filters', async () => {
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h8'])], error: null };

    await renderHome('skill', 'all');

    expect(screen.getByRole('link', { name: /Ah Seng/ }).getAttribute('href'))
      .toBe('/hands/c1?year=all');
  });
});

/**
 * A board used to stop at its fiftieth row with nothing underneath it, so whoever ranked
 * fifty-first simply could not be reached. Each board is now read a sheet of fifty at a time, and
 * the sheet number lives in the address like every other board control, so a refresh, Back, and a
 * shared link all return to the same sheet.
 */
describe('turning the sheet', () => {
  const pager = () => screen.queryByRole('navigation', { name: 'Board sheets' });
  const ranks = () => screen.getAllByRole('listitem')
    .map((row) => row.querySelector('[aria-label^="Rank "]')?.getAttribute('aria-label'));

  // Most boards fit on one sheet, and a pair of dead buttons under a short list is only clutter.
  it('offers no sheet control when the whole board fits on one', async () => {
    db.result = { data: players(50), error: null };
    await renderHome('lifetime', 'all');

    expect(screen.getAllByRole('listitem')).toHaveLength(50);
    expect(pager()).toBeNull();
  });

  /**
   * The fifty-first row is asked for only to learn that it exists. It must never be SHOWN on this
   * sheet, or it would appear again as the first row of the next one.
   */
  it('offers the next sheet when a row beyond this one came back, without showing that row', async () => {
    db.result = { data: players(51), error: null };
    await renderHome('lifetime', 'all');

    expect(screen.getAllByRole('listitem')).toHaveLength(50);
    expect(screen.queryByText('Player 51')).toBeNull();
    expect(screen.getByRole('link', { name: 'Next' }).getAttribute('href'))
      .toBe('/?board=lifetime&year=all&page=2#standings');
    expect(screen.queryByRole('link', { name: 'Previous' })).toBeNull();
    expect(screen.getByText('Ranks 1 to 50')).toBeTruthy();
  });

  it('reads the second sheet from the database and goes on counting ranks from 51', async () => {
    db.result = { data: players(4), error: null };
    await renderHome('lifetime', 'all', undefined, '2');

    expect(db.queries).toEqual([
      { table: 'total_score_board', filters: { variant: 'regular' }, order: TOTAL_SCORE_ORDER, from: 50, to: 100 },
    ]);
    expect(ranks()).toEqual(['Rank 51', 'Rank 52', 'Rank 53', 'Rank 54']);
    expect(screen.getByText('Ranks 51 to 54')).toBeTruthy();
    // Back to the first sheet is the address with no sheet number in it at all.
    expect(screen.getByRole('link', { name: 'Previous' }).getAttribute('href'))
      .toBe('/?board=lifetime&year=all#standings');
    expect(screen.queryByRole('link', { name: 'Next' })).toBeNull();
  });

  it('offers both directions from a sheet in the middle', async () => {
    db.result = { data: players(51), error: null };
    await renderHome('lifetime', 'all', undefined, '3');

    expect(db.queries.map((query) => [query.from, query.to])).toEqual([[100, 150]]);
    expect(screen.getByRole('link', { name: 'Previous' }).getAttribute('href'))
      .toBe('/?board=lifetime&year=all&page=2#standings');
    expect(screen.getByRole('link', { name: 'Next' }).getAttribute('href'))
      .toBe('/?board=lifetime&year=all&page=4#standings');
    expect(screen.getByText('Ranks 101 to 150')).toBeTruthy();
  });

  it('reads the per-year board a sheet at a time too', async () => {
    db.years = [thisYear];
    await renderHome('lifetime', String(thisYear), undefined, '2');

    expect(db.queries).toEqual([{
      table: 'total_score_board_by_year', filters: { variant: 'regular', academic_year: thisYear },
      order: TOTAL_SCORE_ORDER, from: 50, to: 100,
    }]);
  });

  it('turns the sheet on Pts per game', async () => {
    db.rpcResult = {
      data: players(51).map((p) => ({ id: p.id, display_name: p.display_name, house: null, avg_points: 1, games_counted: 3 })),
      error: null,
    };
    await renderHome('form', 'all', undefined, '2');

    expect(db.rpcCalls).toEqual([{ name: 'points_per_game_board', args: { p_academic_year: null, p_variant: 'regular' }, from: 50, to: 100 }]);
    expect(ranks()[0]).toBe('Rank 51');
    expect(screen.getByRole('link', { name: 'Next' }).getAttribute('href'))
      .toBe('/?board=form&year=all&page=3#standings');
  });

  /**
   * Notable wins is the board that will actually outgrow a sheet first. Its filters have to ride
   * along with the sheet number, or turning the sheet would quietly switch the filter off.
   */
  it('turns the sheet on Notable wins, keeping the hand filter', async () => {
    db.notableHands = CATALOGUE;
    db.rpcResult = {
      data: Array.from({ length: 51 }, (_, i) => win(`c${i + 1}`, `Winner ${i + 1}`, '2026-08-27T17:30:00Z', ['h7'])),
      error: null,
    };
    await renderHome('skill', 'all', 'h7', '2');

    expect(db.rpcCalls).toEqual([
      { name: 'notable_wins_board', args: { p_academic_year: null, p_hand_ids: ['h7'], p_variant: 'regular' }, from: 50, to: 100 },
    ]);
    expect(screen.getAllByRole('listitem')).toHaveLength(50);
    expect(screen.queryByText('Winner 51')).toBeNull();
    expect(screen.getByText('Ranks 51 to 100')).toBeTruthy();
    expect(screen.getByRole('link', { name: 'Previous' }).getAttribute('href'))
      .toBe('/?board=skill&year=all&hand=h7#standings');
    expect(screen.getByRole('link', { name: 'Next' }).getAttribute('href'))
      .toBe('/?board=skill&year=all&hand=h7&page=3#standings');
  });

  /**
   * Each of these changes WHICH list is being ranked, and sheet 3 of one list is not a place in
   * another. Carrying the number across would drop a player onto an empty sheet of a shorter
   * board, which reads as the board having lost its players.
   */
  it('starts again at the first sheet when the board, the year or the filter changes', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7'])], error: null };
    const { container } = await renderHome('skill', String(thisYear), 'h7', '3');

    for (const name of ['Total score', 'Pts per game', 'Notable wins', 'All time', academicYearLabel(thisYear), 'Remove All Pungs', 'Clear all']) {
      expect(screen.getByRole('link', { name }).getAttribute('href')).not.toContain('page=');
    }
    expect(container.querySelector('form input[name="page"]')).toBeNull();
  });

  it.each(['0', '-2', 'abc', '1.5'])('treats the unusable sheet number %s as the first sheet', async (page) => {
    await renderHome('lifetime', 'all', undefined, page);

    expect(db.queries.map((query) => [query.from, query.to])).toEqual([[0, 50]]);
  });

  /**
   * A sheet number past the end of the board returns no rows. That is not "nobody has played",
   * and saying so would tell a player the whole leaderboard was empty because of a stale link.
   */
  it('says a sheet past the end is past the end, and offers the way back', async () => {
    db.result = { data: [], error: null };
    await renderHome('lifetime', 'all', undefined, '9');

    expect(screen.getByText('Nothing on this sheet.')).toBeTruthy();
    expect(screen.queryByText('No finished games yet.')).toBeNull();
    expect(screen.getByRole('link', { name: 'First sheet' }).getAttribute('href'))
      .toBe('/?board=lifetime&year=all#standings');
    expect(screen.queryByRole('link', { name: 'Next' })).toBeNull();
  });

  it('says the same of Notable wins rather than claiming no wins exist', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all', undefined, '9');

    expect(screen.getByText('Nothing on this sheet.')).toBeTruthy();
    expect(screen.queryByText('No notable wins yet.')).toBeNull();
  });

  // A failed read is still a failed read on any sheet, and offers no way onward from it.
  it('offers no sheet control on a board that failed to load', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.result = { data: null, error: { message: 'boom' } };
    await renderHome('lifetime', 'all', undefined, '2');

    expect(screen.getByText('Couldn’t load this board')).toBeTruthy();
    expect(pager()).toBeNull();
    consoleError.mockRestore();
  });

  /**
   * Tapped from the bottom of fifty rows. Without somewhere to land, the next sheet would open
   * with the player still looking at its last row. The target holds the game switch and the tab
   * row, so which ladder and which board they are on are both in view above rank 51.
   */
  it('gives the sheet links a place on the page to land', async () => {
    const { container } = await renderHome();

    const landing = container.querySelector('#standings')!;
    expect(landing.contains(screen.getByRole('navigation', { name: 'Game' }))).toBe(true);
    expect(landing.contains(screen.getByRole('navigation', { name: 'Leaderboard' }))).toBe(true);
  });
});

/**
 * Regular and 8 Fei are separate ladders (Bryan, 2026-10-07): a match saved as a fei game counts
 * only on the fei boards. Which ladder a page shows is one more part of the address, `game=fei`,
 * and the regular game is the address WITHOUT it, so every link and bookmark written before 8 Fei
 * existed still opens the board it named.
 */
describe('two ladders', () => {
  const href = (name: string | RegExp) => screen.getByRole('link', { name }).getAttribute('href');

  it('offers both games above the board tabs and marks the one being shown', async () => {
    await renderHome();

    const game = screen.getByRole('navigation', { name: 'Game' });
    expect([...game.querySelectorAll('a')].map((link) => link.textContent)).toEqual(['Regular', '8 Fei']);
    expect(screen.getByRole('link', { name: 'Regular' }).getAttribute('aria-current')).toBe('page');
    expect(screen.getByRole('link', { name: '8 Fei' }).getAttribute('aria-current')).toBeNull();
    // Above the tabs: it is the wider choice, so it comes first in the document.
    expect(game.compareDocumentPosition(screen.getByRole('navigation', { name: 'Leaderboard' })))
      .toBe(Node.DOCUMENT_POSITION_FOLLOWING);
  });

  it('shows the game switch on every board', async () => {
    for (const board of ['lifetime', 'form', 'skill']) {
      cleanup();
      await renderHome(board);
      expect(screen.getByRole('navigation', { name: 'Game' })).toBeDefined();
    }
  });

  it('reads the fei ladder, and only the fei ladder, for Total score', async () => {
    db.years = [thisYear];
    await renderHome('lifetime', 'all', undefined, undefined, 'fei');

    expect(db.queries).toEqual([
      { table: 'total_score_board', filters: { variant: 'fei' }, order: TOTAL_SCORE_ORDER, from: 0, to: 50 },
    ]);
    expect(screen.getByRole('link', { name: '8 Fei' }).getAttribute('aria-current')).toBe('page');

    cleanup();
    db.queries = [];
    await renderHome('lifetime', String(thisYear), undefined, undefined, 'fei');
    expect(db.queries).toEqual([{
      table: 'total_score_board_by_year', filters: { variant: 'fei', academic_year: thisYear },
      order: TOTAL_SCORE_ORDER, from: 0, to: 50,
    }]);
  });

  it('asks Pts per game and Notable wins for the fei ladder', async () => {
    db.notableHands = CATALOGUE;
    await renderHome('form', 'all', undefined, undefined, 'fei');
    expect(db.rpcCalls).toEqual([
      { name: 'points_per_game_board', args: { p_academic_year: null, p_variant: 'fei' }, from: 0, to: 50 },
    ]);

    cleanup();
    db.rpcCalls = [];
    await renderHome('skill', 'all', 'h7', undefined, 'fei');
    expect(db.rpcCalls).toEqual([{
      name: 'notable_wins_board',
      args: { p_academic_year: null, p_hand_ids: ['h7'], p_variant: 'fei' },
      from: 0, to: 50,
    }]);
  });

  /**
   * A year that only the regular ladder played in must not offer itself on the fei ladder, where
   * it would open onto an empty board. So the year list is asked for one game at a time.
   */
  it('asks which years have games on the ladder being shown', async () => {
    await renderHome();
    expect(db.yearReads).toEqual([{ variant: 'regular' }]);

    cleanup();
    db.yearReads = [];
    await renderHome(undefined, undefined, undefined, undefined, 'fei');
    expect(db.yearReads).toEqual([{ variant: 'fei' }]);
  });

  /**
   * The one that matters most. A tab, a pill, a filter chip or a sheet link that forgot the game
   * would quietly move the player onto the other ladder while everything else on the page still
   * looked the same.
   */
  it('keeps every control on the fei ladder once it is chosen', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    db.rpcResult = {
      data: Array.from({ length: 51 }, (_, i) => win(`c${i + 1}`, `Winner ${i + 1}`, '2026-08-27T17:30:00Z', ['h7'])),
      error: null,
    };
    const { container } = await renderHome('skill', String(thisYear), 'h7', '2', 'fei');

    for (const name of [
      'Total score', 'Pts per game', 'Notable wins', 'All time', academicYearLabel(thisYear),
      'Remove All Pungs', 'Clear all', 'Previous', 'Next', 'View hand gallery',
    ]) {
      expect(href(name), name).toContain('game=fei');
    }
    // The filter is a GET form, which REPLACES the whole query string, so it has to carry the game
    // itself or applying a filter would drop the player back onto the regular ladder.
    const submitted = new FormData(container.querySelector('form') as HTMLFormElement);
    expect(submitted.get('game')).toBe('fei');
    expect(href('View hand gallery')).toBe(`/hands?game=fei&year=${thisYear}&hand=h7`);
    expect(href('Next')).toBe(`/?board=skill&game=fei&year=${thisYear}&hand=h7&page=3#standings`);
  });

  it('leaves the game out of every address on the regular ladder', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-08-27T17:30:00Z', ['h7'])], error: null };
    const { container } = await renderHome('skill', String(thisYear), 'h7');

    for (const link of screen.getAllByRole('link')) {
      if (link.textContent === '8 Fei') continue;
      expect(link.getAttribute('href') ?? '', link.textContent ?? '').not.toContain('game=');
    }
    expect(container.querySelector('form input[name="game"]')).toBeNull();
  });

  /**
   * Switching game changes which matches are counted and nothing else: same board, same year,
   * same hand filters. It does go back to the first sheet, because sheet 3 of one ladder is not a
   * place on the other.
   */
  it('switches game keeping the board, year and filters, and starting from the first sheet', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    await renderHome('skill', String(thisYear), 'h7', '3');
    expect(href('8 Fei')).toBe(`/?board=skill&game=fei&year=${thisYear}&hand=h7`);

    cleanup();
    await renderHome('skill', String(thisYear), 'h7', '3', 'fei');
    expect(href('Regular')).toBe(`/?board=skill&year=${thisYear}&hand=h7`);
  });

  /**
   * `prefetch` never reaches the HTML, so this reads it off the elements the switch returns. The
   * switch is its own component, which the page-level walk above does not descend into.
   */
  it('prefetches the other game like the other board tabs', () => {
    const switchLinks = findLinks(GameSwitch({ selected: 'regular', board: 'lifetime', year: 'all', handIds: [] }));

    expect(switchLinks.map((props) => props.href)).toEqual(['/?board=lifetime&year=all', '/?board=lifetime&game=fei&year=all']);
    for (const props of switchLinks) expect(props.prefetch).toBe(true);
  });

  // Same fail-soft posture as `board`: a hand-typed address lands on a real board.
  it.each(['bogus', 'FEI', 'regular ', ['fei', 'regular']])(
    'treats the unusable game value %s as the regular ladder', async (game) => {
      await renderHome('lifetime', 'all', undefined, undefined, game as string | string[]);

      expect(db.queries.map((query) => query.filters)).toEqual([{ variant: 'regular' }]);
      expect(screen.getByRole('link', { name: 'Regular' }).getAttribute('aria-current')).toBe('page');
    },
  );

  // A ladder nobody has played on yet is an empty board, not a broken one.
  it('shows an honest empty fei ladder before any fei match has been saved', async () => {
    await renderHome('lifetime', undefined, undefined, undefined, 'fei');

    expect(screen.getByText('No finished games yet.')).toBeTruthy();
    expect(screen.queryByRole('navigation', { name: 'Academic year' })).toBeNull();
  });
});

/**
 * A board narrowed to one house (Bryan, 2026-10-11). The rule under test in every case is the
 * same: the house is laid on top of what the database ranked, it travels with every link, and it
 * never changes the question the database was asked.
 */
describe('narrowing a board to a house', () => {
  const ranked = (rows: [string, number, number][]) => rows.map(([name, points, overall]) => ({
    id: name, display_name: name, total_points: points, games_played: 3, house: 'orcaella', overall_rank: overall,
  }));

  it('narrows Total score to the chosen house, for all time and for one year', async () => {
    await renderHome(undefined, 'all', undefined, undefined, undefined, 'orcaella');
    expect(db.queries[0].table).toBe('total_score_board');
    expect(db.queries[0].filters).toEqual({ variant: 'regular', house: 'orcaella' });
    // The order is the one the board has always been read in; the house does not disturb it.
    expect(db.queries[0].order).toEqual(TOTAL_SCORE_ORDER);

    cleanup();
    db.queries = [];
    db.years = [thisYear];
    await renderHome(undefined, String(thisYear), undefined, undefined, undefined, 'rusa');
    expect(db.queries[0].table).toBe('total_score_board_by_year');
    expect(db.queries[0].filters).toEqual({ variant: 'regular', academic_year: thisYear, house: 'rusa' });
  });

  it('reads "No house" as the players whose house is empty, not as a house called none', async () => {
    await renderHome(undefined, 'all', undefined, undefined, undefined, 'none');
    expect(db.queries[0].filters).toEqual({ variant: 'regular', house: null });
  });

  it('asks the two function boards the same question as ever and narrows their answer', async () => {
    await renderHome('form', 'all', undefined, undefined, undefined, 'orcaella');
    // The arguments carry no house: the function still ranks everyone.
    expect(db.rpcCalls).toEqual([
      { name: 'points_per_game_board', args: { p_academic_year: null, p_variant: 'regular' }, from: 0, to: 50 },
    ]);
    expect(db.rpcFilters).toEqual([{ name: 'points_per_game_board', column: 'house', value: 'orcaella' }]);

    cleanup();
    db.rpcCalls = []; db.rpcFilters = [];
    await renderHome('skill', 'all', undefined, undefined, undefined, 'none');
    expect(db.rpcCalls[0].args).toEqual({ p_academic_year: null, p_hand_ids: [], p_variant: 'regular' });
    expect(db.rpcFilters).toEqual([{ name: 'notable_wins_board', column: 'house', value: null }]);
  });

  it('sorts both function boards by the rank the database gave, narrowed or not', async () => {
    await renderHome('form', 'all');
    await renderHome('skill', 'all', undefined, undefined, undefined, 'orcaella');
    expect(db.rpcOrders).toEqual([
      { name: 'points_per_game_board', column: 'overall_rank', ascending: true },
      { name: 'notable_wins_board', column: 'overall_rank', ascending: true },
    ]);
  });

  it.each(['gryffindor', 'ORCAELLA', '', ['orcaella', 'rusa']])(
    'treats the unusable house value %j as everyone', async (house) => {
      db.result = { data: ranked([['Ah Seng', 10, 1]]), error: null };
      await renderHome(undefined, 'all', undefined, undefined, undefined, house as string | string[]);
      expect(db.queries[0].filters).toEqual({ variant: 'regular' });
      // Nothing outside the filter's own choices names a house, and no row shows a second number.
      const outside = [...document.querySelectorAll('a')]
        .filter((a) => a.closest('nav[aria-label="House"]') === null)
        .map((a) => a.getAttribute('href') ?? '');
      for (const href of outside) expect(href).not.toContain('house=');
      expect(screen.queryByRole('link', { name: /^Remove .* filter$/ })).toBeNull();
      expect(screen.queryByText('#1')).toBeNull();
    });

  it('shows the place in the house and the place among everyone on a narrowed score board', async () => {
    db.result = { data: ranked([['Bryan', 412, 4], ['Hui', 96, 9], ['Qi', -305, 17]]), error: null };
    await renderHome(undefined, 'all', undefined, undefined, undefined, 'orcaella');

    expect(screen.getByLabelText('Rank 1 here, 4 overall').textContent).toBe('1#4');
    expect(screen.getByLabelText('Rank 2 here, 9 overall').textContent).toBe('2#9');
    expect(screen.getByLabelText('Rank 3 here, 17 overall').textContent).toBe('3#17');
    expect(screen.getByText('Big number: place in the house. Small number: place among everyone.')).toBeTruthy();
  });

  it('shows one number, and no explainer, on a board nobody narrowed', async () => {
    db.result = { data: ranked([['Bryan', 412, 4]]), error: null };
    await renderHome(undefined, 'all');

    expect(screen.getByLabelText('Rank 1').textContent).toBe('1');
    expect(screen.queryByText('#4')).toBeNull();
    expect(screen.queryByText(/Big number/)).toBeNull();
  });

  it('shows both numbers on Pts per game and on Notable wins', async () => {
    db.rpcResult = { data: [
      { id: 'a', display_name: 'Bryan', house: 'orcaella', avg_points: 12.5, games_counted: 4, overall_rank: 3 },
    ], error: null };
    await renderHome('form', 'all', undefined, undefined, undefined, 'orcaella');
    expect(screen.getByLabelText('Rank 1 here, 3 overall').textContent).toBe('1#3');

    cleanup();
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [{ ...win('c9', 'Bryan', '2026-09-12T04:00:00Z', ['h7']), overall_rank: 8 }], error: null };
    await renderHome('skill', 'all', undefined, undefined, undefined, 'orcaella');
    expect(screen.getByText('Rank 1 here, 8 overall')).toBeTruthy();
    expect(screen.getByText('#8')).toBeTruthy();
  });

  it('continues the house place onto the next sheet while the overall place comes from the row', async () => {
    db.result = { data: ranked([['Late', -900, 73]]), error: null };
    await renderHome(undefined, 'all', undefined, '2', undefined, 'orcaella');
    expect(screen.getByLabelText('Rank 51 here, 73 overall')).toBeTruthy();
  });

  it('names the house on an empty narrowed board rather than calling the whole board empty', async () => {
    await renderHome(undefined, 'all', undefined, undefined, undefined, 'rusa');
    expect(screen.getByText('No finished games for Rusa yet.')).toBeTruthy();
    expect(screen.queryByText('No finished games yet.')).toBeNull();

    cleanup();
    await renderHome('form', 'all', undefined, undefined, undefined, 'none');
    expect(screen.getByText('No finished games for players with no house yet.')).toBeTruthy();

    cleanup();
    db.notableHands = CATALOGUE;
    await renderHome('skill', 'all', undefined, undefined, undefined, 'rusa');
    expect(screen.getByText('No notable wins for Rusa yet.')).toBeTruthy();

    cleanup();
    await renderHome('skill', 'all', 'h7', undefined, undefined, 'rusa');
    expect(screen.getByText('No notable wins for Rusa match these hand types.')).toBeTruthy();
  });

  /**
   * The one that matters most. A control that forgot the house would quietly widen the board back
   * to everyone, so EVERY link back into the standings is swept, on the busiest page there is: a
   * long Notable wins board on its second sheet, on the fei ladder, in a year, with a hand filter.
   * The only links allowed to leave the house behind are the ones whose whole job is to change it.
   */
  it('carries the house on every link that stays on the board', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    db.rpcResult = {
      data: Array.from({ length: 51 }, (_, i) => ({ ...win(`c${i}`, `P${i}`, '2026-09-12T04:00:00Z', ['h7']), overall_rank: i + 60 })),
      error: null,
    };
    await renderHome('skill', String(thisYear), 'h7', '2', 'fei', 'orcaella');

    const changesHouse = (a: Element) =>
      a.closest('nav[aria-label="House"]') !== null || (a.getAttribute('aria-label') ?? '').endsWith(' filter');
    const anchors = [...document.querySelectorAll('a')].map((a) => ({ a, href: a.getAttribute('href') ?? '' }));
    const staying = anchors.filter(({ a, href }) => (href.startsWith('/?') || href.startsWith('/hands')) && !changesHouse(a));
    // Game switch (2), tabs (3), year pills (2), hand chip + clear (2), 50 wins, sheet links (2), gallery (1).
    expect(staying.length).toBe(62);
    for (const { href } of staying) expect(href).toContain('house=orcaella');
    // And the hand-type form, which is not a link: it replaces the whole address when submitted.
    const hidden = document.querySelector('form input[type="hidden"][name="house"]') as HTMLInputElement;
    expect(hidden.value).toBe('orcaella');
  });

  it('sends no house anywhere when nobody chose one, so old addresses are unchanged', async () => {
    db.years = [thisYear];
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [win('c1', 'Bryan', '2026-09-12T04:00:00Z', ['h7'])], error: null };
    await renderHome('skill', String(thisYear), 'h7');

    const outside = [...document.querySelectorAll('a')]
      .filter((a) => a.closest('nav[aria-label="House"]') === null)
      .map((a) => a.getAttribute('href') ?? '');
    for (const href of outside) expect(href).not.toContain('house=');
    expect(document.querySelector('form input[name="house"]')).toBeNull();
    expect(db.rpcFilters).toEqual([]);
  });

  it('offers the house filter on all three boards, closed, and returns to the first sheet on a new choice', async () => {
    for (const board of ['lifetime', 'form', 'skill']) {
      await renderHome(board, 'all', undefined, '3', undefined, 'orcaella');
      const panel = screen.getByText('Filter by house').closest('details') as HTMLDetailsElement;
      expect(panel.open).toBe(false);
      const rusa = screen.getByRole('link', { name: 'Rusa' });
      expect(rusa.getAttribute('href')).toBe(`/?board=${board}&year=all&house=rusa`);
      expect(screen.getByRole('link', { name: 'All' }).getAttribute('href')).toBe(`/?board=${board}&year=all`);
      expect(screen.getByRole('link', { name: 'Remove Orcaella filter' }).getAttribute('href')).toBe(`/?board=${board}&year=all`);
      cleanup();
    }
  });

  it('carries the house to the gallery and to each win', async () => {
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [{ ...win('c1', 'Bryan', '2026-09-12T04:00:00Z', ['h7']), overall_rank: 2 }], error: null };
    await renderHome('skill', 'all', 'h7', undefined, undefined, 'orcaella');

    expect(screen.getByRole('link', { name: 'View hand gallery' }).getAttribute('href'))
      .toBe('/hands?year=all&house=orcaella&hand=h7');
    expect(document.querySelector('a[href^="/hands/c1"]')?.getAttribute('href'))
      .toBe('/hands/c1?year=all&house=orcaella&hand=h7');
  });
});

/**
 * Spec 5.1: a player's chosen badges ride on their row of the two Regular player boards. The
 * Notable wins board lists wins, not players, and 8 Fei has no badges, so neither ever asks.
 */
describe('badges on the board', () => {
  const badgeRows = [
    { player_id: 'p2', slot: 2, badge_key: 'legendary_h1', hand_name: 'Thirteen Wonders' },
    { player_id: 'p1', slot: 1, badge_key: 'games_100', hand_name: null },
    { player_id: 'p2', slot: 1, badge_key: 'winnings_500', hand_name: null },
  ];
  const badgesOf = (name: string) => {
    const item = screen.getByText(name).closest('li')!;
    const list = within(item).queryByRole('list', { name: 'Badges' });
    return list ? within(list).getAllByRole('img').map((image) => image.getAttribute('aria-label')) : [];
  };

  it('shows each player\'s badges in slot order on Total score, from one read for the sheet', async () => {
    db.result = { data: players(3), error: null };
    db.badgeResult = { data: badgeRows, error: null };
    await renderHome('lifetime', 'all');

    expect(db.badgeCalls).toEqual([{ p_player_ids: ['p1', 'p2', 'p3'] }]);
    expect(badgesOf('Player 1')).toEqual(['100 games']);
    expect(badgesOf('Player 2')).toEqual(['Reached +500', 'Thirteen Wonders']);
    expect(badgesOf('Player 3')).toEqual([]);

    // The badge line is the row's own grid item, spanning the name and score columns.
    const row = screen.getByText('Player 1').closest('li')!;
    const line = within(row).getByRole('list', { name: 'Badges' });
    expect(line.parentElement).toBe(row);
    expect(line.className.split(' ')).toEqual(expect.arrayContaining(['col-start-2', 'col-span-2']));
  });

  it('shows them on Pts per game too', async () => {
    db.rpcResult = { data: [
      { id: 'p1', display_name: 'Player 1', avg_points: 4, games_counted: 3, house: null, overall_rank: 1 },
      { id: 'p2', display_name: 'Player 2', avg_points: 2, games_counted: 3, house: null, overall_rank: 2 },
    ], error: null };
    db.badgeResult = { data: badgeRows, error: null };
    await renderHome('form', 'all');

    expect(db.badgeCalls).toEqual([{ p_player_ids: ['p1', 'p2'] }]);
    expect(badgesOf('Player 2')).toEqual(['Reached +500', 'Thirteen Wonders']);
  });

  it('runs the board query once and the badge read once, though both wait on the rows', async () => {
    db.rpcResult = { data: [
      { id: 'p1', display_name: 'Player 1', avg_points: 4, games_counted: 3, house: null, overall_rank: 1 },
    ], error: null };
    await renderHome('form', 'all');
    expect(db.rpcExecutions).toEqual(['points_per_game_board']);
    expect(db.badgeCalls).toHaveLength(1);

    cleanup();
    db.badgeCalls = [];
    db.queries = [];
    db.result = { data: players(2), error: null };
    await renderHome('lifetime', 'all');
    expect(db.queries.filter((q) => q.table === 'total_score_board')).toHaveLength(1);
    expect(db.badgeCalls).toHaveLength(1);
  });

  it('reads only the rows on the sheet, never the extra row that says a next sheet exists', async () => {
    db.result = { data: players(51), error: null };
    await renderHome('lifetime', 'all');
    expect(db.badgeCalls).toHaveLength(1);
    expect(db.badgeCalls[0].p_player_ids).toHaveLength(50);
    expect(db.badgeCalls[0].p_player_ids).not.toContain('p51');
  });

  it('never asks for badges on Notable wins', async () => {
    db.notableHands = CATALOGUE;
    db.rpcResult = { data: [win('c1', 'Ah Seng', '2026-09-01T00:00:00Z', ['h1'])], error: null };
    await renderHome('skill', 'all');
    expect(screen.getByText('Ah Seng')).toBeTruthy();
    expect(db.badgeCalls).toEqual([]);
  });

  it('never asks for badges on any 8 Fei board', async () => {
    db.result = { data: players(2), error: null };
    db.rpcResult = { data: [
      { id: 'p1', display_name: 'Player 1', avg_points: 4, games_counted: 3, house: null, overall_rank: 1 },
    ], error: null };
    for (const board of ['lifetime', 'form', 'skill']) {
      cleanup();
      await renderHome(board, 'all', undefined, undefined, 'fei');
    }
    expect(db.badgeCalls).toEqual([]);
  });

  it('asks for nothing when the sheet has no players', async () => {
    await renderHome('lifetime', 'all');
    expect(db.badgeCalls).toEqual([]);
  });

  it('keeps a player\'s badges whatever house the board is narrowed to', async () => {
    db.result = { data: [{ ...players(1)[0], house: 'rusa', overall_rank: 4 }], error: null };
    db.badgeResult = { data: badgeRows, error: null };
    await renderHome('lifetime', 'all', undefined, undefined, undefined, 'rusa');
    expect(db.badgeCalls).toEqual([{ p_player_ids: ['p1'] }]);
    expect(badgesOf('Player 1')).toEqual(['100 games']);
  });

  it('still renders every row, without badges, when the badge read fails', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.result = { data: players(3), error: null };
    db.badgeResult = { data: null, error: { message: 'permission denied' } };
    await renderHome('lifetime', 'all');

    for (const name of ['Player 1', 'Player 2', 'Player 3']) expect(badgesOf(name)).toEqual([]);
    expect(screen.queryByRole('list', { name: 'Badges' })).toBeNull();
    expect(screen.queryByText('Couldn’t load this board')).toBeNull();
    expect(consoleError).toHaveBeenCalledWith('[badges]', 'permission denied');
    consoleError.mockRestore();
  });

  it('still renders the board when the badge read throws', async () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    db.result = { data: players(2), error: null };
    db.badgeRejects = true;
    await renderHome('lifetime', 'all');

    expect(screen.getByText('Player 2')).toBeTruthy();
    expect(screen.queryByRole('list', { name: 'Badges' })).toBeNull();
    expect(consoleError).toHaveBeenCalledWith('[badges]', 'fetch failed');
    consoleError.mockRestore();
  });
});
