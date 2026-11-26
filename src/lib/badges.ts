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
