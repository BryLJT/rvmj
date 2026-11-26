import { describe, it, expect, vi, afterEach, beforeEach } from 'vitest';
import { render, screen, cleanup, fireEvent, waitFor, within } from '@testing-library/react';
import type { MyBadges } from '../../src/lib/badges';

const mocks = vi.hoisted(() => ({ saveBadgeSlots: vi.fn(), getMyBadges: vi.fn() }));
vi.mock('../../src/lib/actions/badges', () => ({ saveBadgeSlots: mocks.saveBadgeSlots, getMyBadges: mocks.getMyBadges }));

import { BadgeSlots } from '../../src/app/account/BadgeSlots';

const WONDERS = 'legendary_aaaaaaaa-0000-0000-0000-000000000001';
const GATES = 'legendary_aaaaaaaa-0000-0000-0000-000000000002';

const mine = (over: Partial<MyBadges> = {}): MyBadges => ({
  status: 'ok',
  earned: [
    { key: 'games_50', handName: null },
    { key: 'games_100', handName: null },
    { key: 'winnings_500', handName: null },
    { key: WONDERS, handName: 'Thirteen Wonders' },
  ],
  legendaryCatalogue: [{ key: WONDERS, handName: 'Thirteen Wonders' }, { key: GATES, handName: 'Nine Gates' }],
  saved: null,
  displayed: [{ key: WONDERS, handName: 'Thirteen Wonders' }, { key: 'winnings_500', handName: null }, { key: 'games_100', handName: null }, null, null],
  progress: { gamesPlayed: 114, bestTotal: 1267 },
  ...over,
});

const show = (data: MyBadges = mine()) => render(<BadgeSlots name="Bryan" house={null} initial={data} />);

const slot = (n: number) => screen.getByRole('button', { name: new RegExp(`^Slot ${n}:`) });
const earnedBadge = (label: string) => within(screen.getByRole('list', { name: 'Earned' })).getByRole('button', { name: new RegExp(`^${label},`) });
const previewBadges = () => within(screen.getByRole('list', { name: 'Badges' })).getAllByRole('img').map((img) => img.getAttribute('aria-label'));
const slotLabels = () => [1, 2, 3, 4, 5].map((n) => slot(n).getAttribute('aria-label'));

beforeEach(() => {
  vi.clearAllMocks();
  mocks.saveBadgeSlots.mockResolvedValue({ status: 'saved' });
  // The re-read after a save; by default it is not available, so the optimistic view stands.
  mocks.getMyBadges.mockResolvedValue({ status: 'failed' });
});
afterEach(cleanup);

describe('BadgeSlots', () => {
  it('previews the row with the displayed badges, in slot order', () => {
    show();
    expect(screen.getByRole('heading', { name: 'Your badges' })).toBeDefined();
    expect(previewBadges()).toEqual(['Thirteen Wonders', 'Reached +500', '100 games']);
    expect(screen.getByText('114 games')).toBeDefined();
  });

  it('says Automatic while nothing is saved, and Your order once it is', () => {
    show();
    expect(screen.getByText('Automatic')).toBeDefined();
    cleanup();
    show(mine({ saved: [WONDERS, 'winnings_500', 'games_100', null, null] }));
    expect(screen.getByText('Your order')).toBeDefined();
  });

  it('shows the five slots, filled and empty', () => {
    show();
    expect(slotLabels()).toEqual(['Slot 1: Thirteen Wonders', 'Slot 2: Reached +500', 'Slot 3: 100 games', 'Slot 4: empty', 'Slot 5: empty']);
  });

  it('tells earned badges apart by where they sit', () => {
    show();
    expect(earnedBadge('100 games').getAttribute('aria-label')).toBe('100 games, in slot 3');
    expect(earnedBadge('50 games').getAttribute('aria-label')).toBe('50 games, not shown');
    expect(screen.getByText('In slot 3')).toBeDefined();
    expect(screen.getByText('Not shown')).toBeDefined();
  });

  /** Moving off automatic starts from the five the row already shows, not from blank. */
  it('puts a badge into the tapped slot, starting from the displayed five', async () => {
    show();
    fireEvent.click(slot(4));
    expect(screen.getByText('Now tap an earned badge for slot 4.')).toBeDefined();
    fireEvent.click(earnedBadge('50 games'));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith([WONDERS, 'winnings_500', 'games_100', 'games_50', null]));
    await waitFor(() => expect(screen.getByText('Your order')).toBeDefined());
    expect(previewBadges()).toEqual(['Thirteen Wonders', 'Reached +500', '100 games', '50 games']);
  });

  it('tap slot 2 then a badge puts that badge at index 1', async () => {
    show(mine({ saved: [null, null, null, null, null], displayed: [null, null, null, null, null] }));
    fireEvent.click(slot(2));
    fireEvent.click(earnedBadge('50 games'));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith([null, 'games_50', null, null, null]));
  });

  it('a badge placed onto a filled slot swaps with the one there', async () => {
    show();
    fireEvent.click(earnedBadge('100 games'));
    expect(screen.getByText('Now tap the slot for 100 games.')).toBeDefined();
    fireEvent.click(slot(1));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith(['games_100', 'winnings_500', WONDERS, null, null]));
    expect(slotLabels().slice(0, 3)).toEqual(['Slot 1: 100 games', 'Slot 2: Reached +500', 'Slot 3: Thirteen Wonders']);
  });

  it('a badge not yet shown replaces the one in the slot it is put in', async () => {
    show();
    fireEvent.click(earnedBadge('50 games'));
    fireEvent.click(slot(2));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith([WONDERS, 'games_50', 'games_100', null, null]));
  });

  it('empties a filled slot, and the empty slot stays empty', async () => {
    show(mine({ saved: [WONDERS, 'winnings_500', 'games_100', null, null] }));
    fireEvent.click(slot(2));
    fireEvent.click(screen.getByRole('button', { name: 'Empty this slot' }));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith([WONDERS, null, 'games_100', null, null]));
    expect(slot(2).getAttribute('aria-label')).toBe('Slot 2: empty');
  });

  it('offers no Empty this slot for an empty slot', () => {
    show();
    fireEvent.click(slot(5));
    expect(screen.queryByRole('button', { name: 'Empty this slot' })).toBeNull();
  });

  it('Cancel drops the pending tap without saving', () => {
    show();
    fireEvent.click(slot(2));
    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }));
    expect(screen.queryByText(/Now tap/)).toBeNull();
    expect(mocks.saveBadgeSlots).not.toHaveBeenCalled();
  });

  it('goes back to automatic and shows what the server now displays', async () => {
    mocks.getMyBadges.mockResolvedValue(mine());
    show(mine({ saved: ['games_50', null, null, null, null], displayed: [{ key: 'games_50', handName: null }, null, null, null, null] }));
    fireEvent.click(screen.getByRole('button', { name: 'Go back to automatic' }));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalledWith(null));
    await waitFor(() => expect(screen.getByText('Automatic')).toBeDefined());
    expect(previewBadges()).toEqual(['Thirteen Wonders', 'Reached +500', '100 games']);
    expect(screen.queryByRole('button', { name: 'Go back to automatic' })).toBeNull();
  });

  /** 5 x 66 px = 330 px: one line inside the 335 px a 375 px phone leaves; still well over 44 px to tap. */
  it('sizes the slots to fit five on one line at 375 px', () => {
    show();
    for (const n of [1, 2, 3, 4, 5]) expect(slot(n).className).toContain('size-[66px]');
    expect(within(slot(1)).getByRole('img').style.width).toBe('64px');
  });

  it('after going back to automatic, a failed re-read says to refresh instead of showing the old row', async () => {
    show(mine({ saved: ['games_50', null, null, null, null], displayed: [{ key: 'games_50', handName: null }, null, null, null, null] }));
    fireEvent.click(screen.getByRole('button', { name: 'Go back to automatic' }));
    await waitFor(() => expect(screen.getByText('Saved. Refresh to see your automatic badges.')).toBeDefined());
    expect(screen.getByText('Automatic')).toBeDefined();
    expect(screen.queryByRole('list', { name: 'Badges' })).toBeNull();
  });

  it('does not save when a badge is put back into the slot it already holds', () => {
    show();
    fireEvent.click(earnedBadge('100 games'));
    fireEvent.click(slot(3));
    fireEvent.click(slot(3));
    fireEvent.click(earnedBadge('100 games'));
    expect(mocks.saveBadgeSlots).not.toHaveBeenCalled();
    expect(screen.getByText('Automatic')).toBeDefined();
    expect(screen.queryByText(/Now tap/)).toBeNull();
  });

  it('shows badges not earned yet, faded and not buttons, with progress', () => {
    show();
    const notYet = screen.getByRole('list', { name: 'Not earned yet' });
    expect(within(notYet).queryAllByRole('button')).toEqual([]);
    expect(within(notYet).getByText('36 more games')).toBeDefined();
    expect(within(notYet).getByText('86 more games')).toBeDefined();
    expect(within(notYet).getAllByText('Best so far +1,267')).toHaveLength(3);
    expect(within(notYet).getByText('Not won yet')).toBeDefined();
    expect(within(notYet).getByText('Nine Gates')).toBeDefined();
    expect(within(notYet).queryByText('Thirteen Wonders')).toBeNull();
  });

  // The visible name already says what the badge is; a labelled picture beside it made a screen
  // reader say every name twice. Same split as the result screen's badges card, the other way round.
  it('names each badge not earned yet once, in words, with the picture hidden', () => {
    show();
    const notYet = screen.getByRole('list', { name: 'Not earned yet' });
    expect(within(notYet).queryAllByRole('img')).toEqual([]);
    const sprite = notYet.querySelector('.badge-sprite')!;
    expect(sprite).not.toBeNull();
    expect(sprite.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(within(notYet).getByText('Nine Gates').closest('[aria-hidden="true"]')).toBeNull();
  });

  it('keeps list semantics on the badge lists for Safari VoiceOver', () => {
    show();
    for (const name of ['Badges', 'Earned', 'Not earned yet']) {
      expect(screen.getByRole('list', { name }).getAttribute('role')).toBe('list');
    }
  });

  it('shows a best total at or below zero as returned, signed', () => {
    show(mine({ earned: [], displayed: [null, null, null, null, null], progress: { gamesPlayed: 3, bestTotal: -40 } }));
    expect(screen.getAllByText('Best so far -40')).toHaveLength(4);
  });

  it('a failed save says so and puts the previous arrangement back', async () => {
    mocks.saveBadgeSlots.mockResolvedValue({ status: 'failed' });
    show();
    fireEvent.click(earnedBadge('100 games'));
    fireEvent.click(slot(1));
    await waitFor(() => expect(screen.getByText(/Could not save that just now/)).toBeDefined());
    expect(slotLabels()).toEqual(['Slot 1: Thirteen Wonders', 'Slot 2: Reached +500', 'Slot 3: 100 games', 'Slot 4: empty', 'Slot 5: empty']);
    expect(screen.getByText('Automatic')).toBeDefined();
    expect(previewBadges()).toEqual(['Thirteen Wonders', 'Reached +500', '100 games']);
  });

  it('a save that throws is treated as failed too', async () => {
    mocks.saveBadgeSlots.mockRejectedValue(new Error('offline'));
    show();
    fireEvent.click(slot(4));
    fireEvent.click(earnedBadge('50 games'));
    await waitFor(() => expect(screen.getByText(/Could not save that just now/)).toBeDefined());
    expect(slot(4).getAttribute('aria-label')).toBe('Slot 4: empty');
  });

  it('says when the sign-in expired', async () => {
    mocks.saveBadgeSlots.mockResolvedValue({ status: 'expired' });
    show();
    fireEvent.click(slot(4));
    fireEvent.click(earnedBadge('50 games'));
    await waitFor(() => expect(screen.getByText(/sign-in expired/i)).toBeDefined());
  });

  it('disables every control while a save is in flight', async () => {
    let finish: (value: unknown) => void = () => {};
    mocks.saveBadgeSlots.mockImplementation(() => new Promise((resolve) => { finish = resolve; }));
    show();
    fireEvent.click(slot(4));
    fireEvent.click(earnedBadge('50 games'));
    await waitFor(() => expect(mocks.saveBadgeSlots).toHaveBeenCalled());
    for (const button of screen.getAllByRole('button')) expect((button as HTMLButtonElement).disabled).toBe(true);
    finish({ status: 'saved' });
    await waitFor(() => expect((slot(1) as HTMLButtonElement).disabled).toBe(false));
  });

  it('with nothing earned shows empty slots and only the not-earned list', () => {
    show(mine({ earned: [], displayed: [null, null, null, null, null], progress: { gamesPlayed: 0, bestTotal: 0 } }));
    expect(slotLabels()).toEqual(['Slot 1: empty', 'Slot 2: empty', 'Slot 3: empty', 'Slot 4: empty', 'Slot 5: empty']);
    expect(screen.queryByRole('list', { name: 'Earned' })).toBeNull();
    expect(screen.getByRole('list', { name: 'Not earned yet' })).toBeDefined();
    expect(screen.queryByRole('list', { name: 'Badges' })).toBeNull();
  });
});
