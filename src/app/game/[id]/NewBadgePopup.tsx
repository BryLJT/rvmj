'use client';

import Link from 'next/link';
import { useEffect, useId, useRef, useState, type KeyboardEvent, type MouseEvent } from 'react';
import { Button } from '../../../components/ui';
import { BadgeSprite } from '../../../components/BadgeSprite';
import { badgeLabel } from '../../../lib/badge-art';
import type { ShownBadge } from '../../../lib/badges';

const FOCUSABLE = 'button:not([disabled]), a[href]';

/** One plain line saying what the badge is for. */
function badgeMeaning({ key, handName }: ShownBadge): string {
  const games = /^games_(\d+)$/.exec(key);
  if (games) return `You have played ${Number(games[1]).toLocaleString('en-US')} games at RVMJ.`;
  const winnings = /^winnings_(\d+)$/.exec(key);
  if (winnings) return `Your total score reached +${Number(winnings[1]).toLocaleString('en-US')} points.`;
  return handName ? `You won ${handName}.` : 'You won a legendary hand.';
}

/**
 * "New badge", over the result screen, for a player who earned badges in the match this phone
 * just watched end. One badge at a time; "Nice" on the last one closes it and leaves the same
 * result screen everyone else sees. Escape and the backdrop close it too: it only announces, so
 * there is nothing to lose by leaving early.
 *
 * Focus handling follows GameChoiceDialog: the heading takes focus (on open and on every new
 * badge, so each is read out) and Tab stays inside. On close, focus goes to `returnFocusTo()`
 * (the result screen names its badges card, or its title). The opener is only a fallback, and
 * only while it is still on the page: this pop-up opens by itself when a realtime read lands, so
 * the "opener" is usually <body>, or a button the end-game flow has since taken away.
 *
 * Escape is heard on the whole document, for the same reason: nothing guarantees focus is
 * inside the dialog when somebody reaches for it.
 */
export function NewBadgePopup({ badges, onClose, returnFocusTo }: {
  badges: ShownBadge[];
  onClose: () => void;
  /** Where focus should land once the pop-up has gone. */
  returnFocusTo?: () => HTMLElement | null;
}) {
  const eyebrowId = useId();
  const titleId = useId();
  const dialogRef = useRef<HTMLDivElement>(null);
  const titleRef = useRef<HTMLHeadingElement>(null);
  const [index, setIndex] = useState(0);
  const badge = badges[index];
  const last = index === badges.length - 1;
  const label = badgeLabel(badge.key, badge.handName);

  // Latest props, read from effects that run once: a parent re-render must not re-arm them.
  const onCloseRef = useRef(onClose);
  const returnFocusRef = useRef(returnFocusTo);
  useEffect(() => {
    onCloseRef.current = onClose;
    returnFocusRef.current = returnFocusTo;
  });

  useEffect(() => {
    const opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    return () => {
      const target = returnFocusRef.current?.() ?? (opener?.isConnected ? opener : null);
      target?.focus();
    };
  }, []);
  useEffect(() => { titleRef.current?.focus(); }, [index]);

  useEffect(() => {
    const onEscape = (event: globalThis.KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      event.preventDefault();
      onCloseRef.current();
    };
    document.addEventListener('keydown', onEscape);
    return () => document.removeEventListener('keydown', onEscape);
  }, []);

  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key !== 'Tab') return;
    event.stopPropagation();
    const focusable = Array.from(dialogRef.current?.querySelectorAll<HTMLElement>(FOCUSABLE) ?? []);
    const first = focusable[0];
    const final = focusable[focusable.length - 1];
    if (!first || !final) return;
    const active = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    if (!active || !focusable.includes(active)) {
      event.preventDefault();
      (event.shiftKey ? final : first).focus();
    } else if (event.shiftKey && active === first) {
      event.preventDefault();
      final.focus();
    } else if (!event.shiftKey && active === final) {
      event.preventDefault();
      first.focus();
    }
  }

  // mousedown, not click, as in GameChoiceDialog: a press that slides off a button is not a close.
  function handleBackdrop(event: MouseEvent<HTMLDivElement>) {
    if (event.target === event.currentTarget) onClose();
  }

  return (
    <div data-testid="new-badge-backdrop" onMouseDown={handleBackdrop}
      className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-ink/60 p-4">
      <div ref={dialogRef} role="dialog" aria-modal="true" aria-labelledby={`${eyebrowId} ${titleId}`}
        onKeyDown={handleKeyDown}
        className="w-full max-w-sm rounded-[16px] border-2 border-ink bg-surface p-5 text-center shadow-[0_6px_0_#142D37] sm:p-6">
        <p id={eyebrowId} className="text-xs font-bold uppercase tracking-[0.18em] text-amber">
          New badge · {index + 1} of {badges.length}
        </p>
        <div className="mx-auto mt-4 flex w-fit items-center justify-center rounded-[14px] border-2 border-ink bg-amber-soft p-4">
          <BadgeSprite badgeKey={badge.key} handName={badge.handName} size={128} label={label} />
        </div>
        <h2 ref={titleRef} tabIndex={-1} id={titleId} className="mt-4 text-2xl font-extrabold tracking-[-0.04em] focus:outline-none!">
          {label}
        </h2>
        <p className="mt-2 text-sm leading-6 text-muted">{badgeMeaning(badge)}</p>
        <div className="mt-5 flex flex-col gap-3">
          <Button className="w-full" onClick={() => (last ? onClose() : setIndex(index + 1))}>
            {last ? 'Nice' : 'Next badge'}
          </Button>
          <Link href="/account" className="inline-flex min-h-11 items-center justify-center font-semibold text-cobalt">
            Choose where it shows
          </Link>
        </div>
      </div>
    </div>
  );
}
