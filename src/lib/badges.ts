import { createAdminClient } from './supabase/admin';

/** One badge a player chose to show, as the board and profile render it. */
export type ShownBadge = { key: string; handName: string | null };

/**
 * The badges each player shows, in slot order, from ONE `displayed_badges` read for the whole
 * sheet (never one per row). Players with nothing shown are absent from the map.
 *
 * Badges decorate a board; they never hold it up. Any failure is logged as `[badges]` and answered
 * with an empty map, so the rows still render, just without badges.
 */
export async function readDisplayedBadges(playerIds: string[]): Promise<Map<string, ShownBadge[]>> {
  const shown = new Map<string, ShownBadge[]>();
  if (playerIds.length === 0) return shown;
  try {
    const { data, error } = await createAdminClient().rpc('displayed_badges', { p_player_ids: playerIds });
    if (error) {
      console.error('[badges]', error.message);
      return shown;
    }
    const rows = ((data ?? []) as Record<string, unknown>[])
      .filter((row) => typeof row.player_id === 'string' && typeof row.badge_key === 'string')
      .sort((a, b) => Number(a.slot) - Number(b.slot));
    for (const row of rows) {
      const badges = shown.get(row.player_id as string) ?? [];
      badges.push({ key: row.badge_key as string, handName: typeof row.hand_name === 'string' ? row.hand_name : null });
      shown.set(row.player_id as string, badges);
    }
    return shown;
  } catch (cause) {
    console.error('[badges]', cause instanceof Error ? cause.message : cause);
    return new Map();
  }
}

/**
 * What Settings needs to draw "Your badges". `saved` is null while the player is on automatic.
 * `displayed` is always five entries, by slot: null is an empty slot (or a saved badge no longer
 * earned). Lives here, not in actions/badges.ts, because a 'use server' file may export only
 * async functions.
 */
export type MyBadges = {
  status: 'ok';
  earned: ShownBadge[];
  /** Every hand badge there is (legendary, rare, uncommon), whether earned or not, for Settings. */
  handCatalogue: { key: string; handName: string }[];
  saved: (string | null)[] | null;
  displayed: (ShownBadge | null)[];
  progress: { gamesPlayed: number; bestTotal: number };
};

export type MyBadgesResult = MyBadges | { status: 'expired' | 'failed' };

export type SaveBadgeSlotsResult = { status: 'saved' | 'expired' | 'invalid' | 'failed' };

/** This match's new badges by player id, for the result screen. Players with none are absent. */
export type MatchBadgesResult =
  | { status: 'ok'; byPlayer: Record<string, ShownBadge[]> }
  | { status: 'expired' | 'failed' };
