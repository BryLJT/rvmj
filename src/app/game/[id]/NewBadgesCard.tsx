import { useId, type Ref } from 'react';
import { BadgeSprite } from '../../../components/BadgeSprite';
import { badgeLabel } from '../../../lib/badge-art';
import type { ShownBadge } from '../../../lib/badges';

/**
 * "New badges at this table": the badges earned in this match, grouped by player in seat order,
 * the same on every phone. Draws nothing when nobody earned anything, so the result screen is
 * then exactly what it was before badges existed.
 *
 * The heading takes focus programmatically (tabIndex -1): it is where the "New badge" pop-up
 * hands focus back when it closes. Never a Tab stop, so it draws no focus outline
 * (`!` because the unlayered :focus-visible rule in globals.css outranks plain utilities).
 */
export function NewBadgesCard({ players, byPlayer, headingRef }: {
  players: { playerId: string; name: string }[];
  byPlayer: Record<string, ShownBadge[]>;
  headingRef?: Ref<HTMLHeadingElement>;
}) {
  const headingId = useId();
  const earners = players.filter((p) => (byPlayer[p.playerId]?.length ?? 0) > 0);
  if (earners.length === 0) return null;
  const count = earners.reduce((sum, p) => sum + byPlayer[p.playerId].length, 0);

  return (
    <section aria-labelledby={headingId} className="mt-5 rounded-[12px] border-2 border-ink bg-amber-soft px-4 py-4">
      <div className="flex items-baseline justify-between gap-3">
        <h2 ref={headingRef} tabIndex={-1} id={headingId} className="text-xs font-bold uppercase tracking-[0.18em] text-amber focus:outline-none!">New badges at this table</h2>
        <p className="shrink-0 text-xs font-bold text-amber">{count} earned</p>
      </div>
      <ul role="list" className="mt-3 flex flex-col gap-4">
        {earners.map((p) => (
          <li key={p.playerId} data-player={p.name}>
            <p className="font-bold text-ink">{p.name}</p>
            <ul role="list" className="mt-2 flex flex-wrap gap-3">
              {byPlayer[p.playerId].map((badge) => {
                const label = badgeLabel(badge.key, badge.handName);
                return (
                  <li key={badge.key} className="flex w-20 flex-col items-center gap-1 text-center">
                    <BadgeSprite badgeKey={badge.key} handName={badge.handName} size={64} label={label} />
                    {/* The picture already carries the name for a screen reader; this is for eyes. */}
                    <span aria-hidden="true" className="text-xs font-semibold leading-4 text-ink">{label}</span>
                  </li>
                );
              })}
            </ul>
          </li>
        ))}
      </ul>
    </section>
  );
}
