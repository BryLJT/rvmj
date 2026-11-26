'use client';
import { useState } from 'react';
import { BadgeSprite } from '../../components/BadgeSprite';
import { Button, LiveRegion } from '../../components/ui';
import { badgeLabel, LADDER_ART } from '../../lib/badge-art';
import { getMyBadges, saveBadgeSlots } from '../../lib/actions/badges';
import type { MyBadges, SaveBadgeSlotsResult, ShownBadge } from '../../lib/badges';
import { NO_HOUSE_LABEL, type House } from '../../lib/houses';

type Pick = { kind: 'slot'; index: number } | { kind: 'badge'; key: string } | null;
type View = { saved: (string | null)[] | null; displayed: (ShownBadge | null)[] };

const ERRORS: Record<Exclude<SaveBadgeSlotsResult['status'], 'saved'>, string> = {
  expired: 'Your sign-in expired. Sign in again to change your badges.',
  invalid: 'That arrangement could not be saved. Refresh and try again.',
  failed: 'Could not save that just now. Your badges are back as they were. Try again.',
};

const label = (badge: ShownBadge) => badgeLabel(badge.key, badge.handName);

/** '+1,267', '-40', '0': the best running total exactly as the database returned it, signed. */
const signed = (n: number) => `${n > 0 ? '+' : n < 0 ? '-' : ''}${Math.abs(n).toLocaleString('en-US')}`;

/** What a badge not yet earned still needs. */
function progressText(key: string, progress: MyBadges['progress']): string {
  const games = /^games_(\d+)$/.exec(key);
  if (games) {
    const left = Math.max(Number(games[1]) - progress.gamesPlayed, 0);
    return `${left} more game${left === 1 ? '' : 's'}`;
  }
  if (/^winnings_\d+$/.test(key)) return `Best so far ${signed(progress.bestTotal)}`;
  return 'Not won yet';
}

/**
 * "Your badges" (spec 5.2). Tap a slot then an earned badge, or a badge then a slot. Placing onto
 * a filled slot swaps the two; a badge not yet shown simply takes the slot. Every change saves at
 * once (there is no Save button) and the controls are disabled while it does. A failed save puts
 * the previous arrangement back and says so.
 *
 * On automatic, the arrangement being edited is the five the row shows right now, so the first
 * change keeps everything the player already sees. After a save the server is re-read, because
 * only the database knows what automatic picks; if that re-read fails, the saved view stands.
 */
export function BadgeSlots({ name, house, initial }: { name: string; house: House | null; initial: MyBadges }) {
  const [view, setView] = useState<View>({ saved: initial.saved, displayed: initial.displayed });
  const [pick, setPick] = useState<Pick>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string>();
  const [notice, setNotice] = useState<string>();
  const { earned, legendaryCatalogue, progress } = initial;

  const byKey = new Map(earned.map((badge) => [badge.key, badge]));
  const slots = view.displayed.map((badge) => badge?.key ?? null);
  const shown = view.displayed.filter((badge): badge is ShownBadge => badge !== null);
  const notEarned = [
    ...Object.keys(LADDER_ART).map((key) => ({ key, handName: null as string | null })),
    ...legendaryCatalogue,
  ].filter((badge) => !byKey.has(badge.key));

  const save = async (next: (string | null)[] | null) => {
    const before = view;
    setPick(null);
    setError(undefined);
    setNotice(undefined);
    setBusy(true);
    if (next) setView({ saved: next, displayed: next.map((key) => (key ? byKey.get(key) ?? null : null)) });
    let outcome: SaveBadgeSlotsResult['status'];
    try {
      outcome = (await saveBadgeSlots(next)).status;
    } catch {
      outcome = 'failed';
    }
    if (outcome === 'saved') {
      const fresh = await getMyBadges().catch(() => null);
      if (fresh?.status === 'ok') setView({ saved: fresh.saved, displayed: fresh.displayed });
      // Back on automatic but the re-read failed: only the database knows the automatic five, so
      // show none rather than the old order under an "Automatic" label, and say how to see them.
      else if (!next) {
        setView({ saved: null, displayed: before.displayed.map(() => null) });
        setNotice('Saved. Refresh to see your automatic badges.');
      }
    } else {
      setView(before);
      setError(ERRORS[outcome]);
    }
    setBusy(false);
  };

  const place = (key: string, index: number) => {
    const next = [...slots];
    const from = next.indexOf(key);
    if (from !== -1) next[from] = next[index];
    next[index] = key;
    // Put back where it already is: nothing changed, so there is nothing to save.
    if (next.every((slotKey, i) => slotKey === slots[i])) return setPick(null);
    void save(next);
  };

  const tapSlot = (index: number) => {
    if (pick?.kind === 'badge') return place(pick.key, index);
    setPick(pick?.kind === 'slot' && pick.index === index ? null : { kind: 'slot', index });
  };

  const tapBadge = (key: string) => {
    if (pick?.kind === 'slot') return place(key, pick.index);
    setPick(pick?.kind === 'badge' && pick.key === key ? null : { kind: 'badge', key });
  };

  const emptySlot = () => {
    if (pick?.kind !== 'slot') return;
    const next = [...slots];
    next[pick.index] = null;
    void save(next);
  };

  const prompt = busy ? 'Saving…'
    : pick?.kind === 'slot' ? `Now tap an earned badge for slot ${pick.index + 1}.`
    : pick?.kind === 'badge' ? `Now tap the slot for ${badgeLabel(pick.key, byKey.get(pick.key)?.handName)}.`
    : earned.length > 0 ? 'Tap a slot, then a badge. Or a badge, then a slot.'
    : 'Badges you earn can go in these slots.';

  const pickedSlotFilled = pick?.kind === 'slot' && slots[pick.index] !== null;

  return (
    <section aria-labelledby="badges-title" className="mt-8">
      <h2 id="badges-title" className="text-xl font-extrabold tracking-tight">Your badges</h2>
      <p className="mt-1 text-xs text-muted">How your row looks on Total score and Pts per game.</p>

      <div style={house ? { backgroundColor: house.fill, color: house.text } : undefined}
        className={`mt-3 rounded-[12px] px-3 py-3 ${house ? 'border-2 border-ink' : 'border border-divider bg-surface'}`}>
        <p className={`truncate font-bold ${house ? '' : 'text-ink'}`}>{name}</p>
        <p className={`truncate text-xs font-semibold ${house ? '' : 'text-muted'}`}>{house ? house.name : NO_HOUSE_LABEL}</p>
        <p className={`truncate text-xs ${house ? '' : 'text-muted'}`}>{`${progress.gamesPlayed} game${progress.gamesPlayed === 1 ? '' : 's'}`}</p>
        {shown.length > 0 ? (
          <ul role="list" aria-label="Badges" className="mt-1 flex flex-wrap gap-1">
            {shown.map((badge) => (
              <li key={badge.key}><BadgeSprite badgeKey={badge.key} handName={badge.handName} size={32} label={label(badge)} /></li>
            ))}
          </ul>
        ) : null}
      </div>

      <div className="mt-6 flex items-baseline justify-between gap-3">
        <h3 className="text-sm font-bold">Your 5 slots</h3>
        <span className="text-xs font-bold text-muted">{view.saved ? 'Your order' : 'Automatic'}</span>
      </div>
      <ol className="mt-2 flex flex-wrap justify-between sm:justify-start sm:gap-3">
        {view.displayed.map((badge, index) => {
          const selected = pick?.kind === 'slot' && pick.index === index;
          return (
            <li key={index}>
              <button type="button" disabled={busy || earned.length === 0} onClick={() => tapSlot(index)}
                aria-pressed={selected} aria-label={`Slot ${index + 1}: ${badge ? label(badge) : 'empty'}`}
                className={`flex size-[66px] items-center justify-center rounded-[10px] border disabled:cursor-not-allowed ${selected ? 'border-cobalt ring-2 ring-cobalt' : badge ? 'border-ink' : 'border-dashed border-divider'} ${badge ? 'bg-surface' : ''} ${busy ? 'opacity-45' : ''}`}>
                {badge ? <BadgeSprite badgeKey={badge.key} handName={badge.handName} size={64} label={label(badge)} /> : null}
              </button>
            </li>
          );
        })}
      </ol>
      <p aria-live="polite" className="mt-3 text-sm font-semibold text-cobalt">{prompt}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        {pickedSlotFilled ? <Button variant="secondary" disabled={busy} onClick={emptySlot}>Empty this slot</Button> : null}
        {pick ? <Button variant="quiet" disabled={busy} onClick={() => setPick(null)}>Cancel</Button> : null}
        {view.saved && !pick ? <Button variant="secondary" disabled={busy} onClick={() => void save(null)}>Go back to automatic</Button> : null}
      </div>
      <LiveRegion tone="error" message={error} />
      <LiveRegion tone="info" message={notice} />

      {earned.length > 0 ? (
        <>
          <h3 className="mt-6 text-sm font-bold">Earned</h3>
          <ul role="list" aria-label="Earned" className="mt-2 grid grid-cols-2 gap-2">
            {earned.map((badge) => {
              const at = slots.indexOf(badge.key);
              const status = at === -1 ? 'Not shown' : `In slot ${at + 1}`;
              const selected = pick?.kind === 'badge' && pick.key === badge.key;
              return (
                <li key={badge.key}>
                  <button type="button" disabled={busy} onClick={() => tapBadge(badge.key)} aria-pressed={selected}
                    aria-label={`${label(badge)}, ${status.toLowerCase()}`}
                    className={`flex min-h-11 w-full items-center gap-3 rounded-[12px] border-2 bg-surface p-2 text-left disabled:cursor-not-allowed disabled:opacity-45 ${selected ? 'border-cobalt ring-2 ring-cobalt' : 'border-divider'}`}>
                    <BadgeSprite badgeKey={badge.key} handName={badge.handName} size={64} label={label(badge)} />
                    <span className="min-w-0">
                      <span className="block text-sm font-bold [overflow-wrap:anywhere]">{label(badge)}</span>
                      <span className={`block text-xs ${at === -1 ? 'text-muted' : 'font-semibold text-cobalt'}`}>{status}</span>
                    </span>
                  </button>
                </li>
              );
            })}
          </ul>
        </>
      ) : null}

      {notEarned.length > 0 ? (
        <>
          <h3 className="mt-6 text-sm font-bold">Not earned yet</h3>
          <ul role="list" aria-label="Not earned yet" className="mt-2 grid grid-cols-2 gap-2">
            {notEarned.map((badge) => (
              <li key={badge.key} className="flex items-center gap-3 rounded-[12px] border border-dashed border-divider p-2">
                {/* The name beside it is what a screen reader reads; the picture would say it again. */}
                <span aria-hidden="true" className="opacity-40 grayscale"><BadgeSprite badgeKey={badge.key} handName={badge.handName} size={64} label={label(badge)} /></span>
                <span className="min-w-0">
                  <span className="block text-sm font-bold text-muted [overflow-wrap:anywhere]">{label(badge)}</span>
                  <span className="block text-xs text-muted">{progressText(badge.key, progress)}</span>
                </span>
              </li>
            ))}
          </ul>
        </>
      ) : null}
    </section>
  );
}
