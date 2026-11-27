'use server';
import { createServerSupabase } from '../supabase/server';
import { createAdminClient } from '../supabase/admin';
import { LADDER_ART } from '../badge-art';
// A 'use server' file may export nothing but async functions, so the result types live in ../badges.
import type { MatchBadgesResult, MyBadgesResult, SaveBadgeSlotsResult, ShownBadge } from '../badges';

const SLOT_COUNT = 5;

/** The exact texts set_badge_slots raises (0022). Each is the player's arrangement being refused. */
const REFUSALS = new Set(['badge not earned', 'badge placed twice', 'five slots expected', 'no such player']);

const LADDER_ORDER = Object.keys(LADDER_ART);

const RARITY_ORDER = ['legendary', 'rare', 'uncommon'];

const rarityRank = (key: string) => {
  const rank = RARITY_ORDER.indexOf(key.slice(0, key.indexOf('_')));
  return rank === -1 ? RARITY_ORDER.length : rank;
};

/** Games steps, then winnings steps, each low to high; then hands: legendary, rare, uncommon, each by name. */
function catalogueOrder(a: ShownBadge, b: ShownBadge): number {
  const ia = LADDER_ORDER.indexOf(a.key);
  const ib = LADDER_ORDER.indexOf(b.key);
  if (ia !== -1 || ib !== -1) return (ia === -1 ? Infinity : ia) - (ib === -1 ? Infinity : ib);
  return rarityRank(a.key) - rarityRank(b.key)
    || (a.handName ?? '').localeCompare(b.handName ?? '') || a.key.localeCompare(b.key);
}

function fail(message: string): { status: 'failed' } {
  console.error('[badges]', message);
  return { status: 'failed' };
}

/**
 * Everything Settings needs to draw "Your badges", for the signed-in player only. Like renameMe,
 * this takes no player id: identity comes from the session cookie and nowhere else.
 */
export async function getMyBadges(): Promise<MyBadgesResult> {
  try {
    const supabase = await createServerSupabase();
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return { status: 'expired' };

    const admin = createAdminClient();
    const [earnedRead, displayedRead, progressRead, savedRead, handsRead] = await Promise.all([
      admin.rpc('player_badges', { p_player_ids: [user.id] }),
      admin.rpc('displayed_badges', { p_player_ids: [user.id] }),
      admin.rpc('badge_progress', { p_player_id: user.id }),
      admin.from('player_badge_slots').select('slots').eq('player_id', user.id).maybeSingle(),
      admin.from('notable_hands').select('id, name, rarity').in('rarity', RARITY_ORDER).order('name').order('id'),
    ]);
    for (const read of [earnedRead, displayedRead, progressRead, savedRead, handsRead]) {
      if (read.error) return fail(read.error.message);
    }

    const earned = ((earnedRead.data ?? []) as Record<string, unknown>[])
      .filter((row) => typeof row.badge_key === 'string')
      .map((row) => ({ key: row.badge_key as string, handName: typeof row.hand_name === 'string' ? row.hand_name : null }))
      .sort(catalogueOrder);

    // Padded by slot NUMBER, not compacted: a saved empty slot stays where the player left it.
    const displayed: (ShownBadge | null)[] = Array(SLOT_COUNT).fill(null);
    for (const row of (displayedRead.data ?? []) as Record<string, unknown>[]) {
      const slot = Number(row.slot);
      if (!Number.isInteger(slot) || slot < 1 || slot > SLOT_COUNT || typeof row.badge_key !== 'string') continue;
      displayed[slot - 1] = { key: row.badge_key, handName: typeof row.hand_name === 'string' ? row.hand_name : null };
    }

    const progressRow = (Array.isArray(progressRead.data) ? progressRead.data[0] : progressRead.data) as
      { games_played?: unknown; best_total?: unknown } | null | undefined;

    const savedSlots = (savedRead.data as { slots?: unknown } | null)?.slots;
    const saved = Array.isArray(savedSlots)
      ? Array.from({ length: SLOT_COUNT }, (_, i) => (typeof savedSlots[i] === 'string' ? savedSlots[i] as string : null))
      : null;

    // Keyed exactly as 0023 keys a hand badge: the hand's rarity, then its id.
    const handCatalogue = ((handsRead.data ?? []) as { id: unknown; name: unknown; rarity: unknown }[])
      .filter((hand) => typeof hand.id === 'string' && typeof hand.name === 'string'
        && typeof hand.rarity === 'string' && RARITY_ORDER.includes(hand.rarity))
      .map((hand) => ({ key: `${hand.rarity as string}_${hand.id as string}`, handName: hand.name as string }))
      .sort(catalogueOrder);

    return {
      status: 'ok',
      earned,
      handCatalogue,
      saved,
      displayed,
      progress: { gamesPlayed: Number(progressRow?.games_played) || 0, bestTotal: Number(progressRow?.best_total) || 0 },
    };
  } catch (cause) {
    return fail(cause instanceof Error ? cause.message : String(cause));
  }
}

/**
 * Save the signed-in player's five slots, or null to go back to automatic. The slots are untrusted:
 * their shape is checked here, and the database checks every placed badge is earned. Any refusal
 * is `invalid`; the refusal text is for the operator, never shown to a player.
 */
export async function saveBadgeSlots(slots: (string | null)[] | null): Promise<SaveBadgeSlotsResult> {
  try {
    if (slots !== null && (!Array.isArray(slots) || slots.length !== SLOT_COUNT
      || !slots.every((slot) => slot === null || typeof slot === 'string'))) {
      return { status: 'invalid' };
    }

    const supabase = await createServerSupabase();
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return { status: 'expired' };

    const { error } = await createAdminClient().rpc('set_badge_slots', { p_player_id: user.id, p_slots: slots });
    if (error) {
      if (REFUSALS.has(error.message)) return { status: 'invalid' };
      return fail(error.message);
    }
    return { status: 'saved' };
  } catch (cause) {
    return fail(cause instanceof Error ? cause.message : String(cause));
  }
}

/**
 * The badges each player EARNED in this match, for the result screen every phone at the table
 * shows. Players who earned nothing are absent. match_badges answers nothing for a game that is
 * not an ended Regular match, so this never announces a badge for a live or fei game.
 */
export async function getMatchBadges(gameId: string): Promise<MatchBadgesResult> {
  try {
    const supabase = await createServerSupabase();
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return { status: 'expired' };

    const { data, error } = await createAdminClient().rpc('match_badges', { p_game_id: gameId });
    if (error) return fail(error.message);

    const byPlayer: Record<string, ShownBadge[]> = {};
    for (const row of (data ?? []) as Record<string, unknown>[]) {
      if (typeof row.player_id !== 'string' || typeof row.badge_key !== 'string') continue;
      (byPlayer[row.player_id] ??= []).push({
        key: row.badge_key, handName: typeof row.hand_name === 'string' ? row.hand_name : null,
      });
    }
    for (const badges of Object.values(byPlayer)) badges.sort(catalogueOrder);
    return { status: 'ok', byPlayer };
  } catch (cause) {
    return fail(cause instanceof Error ? cause.message : String(cause));
  }
}
