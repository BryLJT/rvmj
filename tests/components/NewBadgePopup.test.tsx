import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { NewBadgePopup } from '../../src/app/game/[id]/NewBadgePopup';

afterEach(cleanup);

const WONDERS = 'legendary_aaaaaaaa-0000-0000-0000-000000000001';
const two = [{ key: 'games_100', handName: null }, { key: 'winnings_1000', handName: null }];

describe('NewBadgePopup', () => {
  it('shows one badge at a time, large, named, with what it means', () => {
    render(<NewBadgePopup badges={two} onClose={() => {}} />);
    const dialog = screen.getByRole('dialog');
    expect(dialog.getAttribute('aria-modal')).toBe('true');
    expect(screen.getByText('New badge · 1 of 2')).toBeDefined();
    expect(screen.getByRole('heading', { name: '100 games' })).toBeDefined();
    expect(screen.getByRole('img', { name: '100 games' }).style.width).toBe('128px');
    expect(screen.getByText('You have played 100 games at RVMJ.')).toBeDefined();
    expect(screen.getByRole('link', { name: 'Choose where it shows' }).getAttribute('href')).toBe('/account');
    expect(screen.getByRole('button', { name: 'Next badge' })).toBeDefined();
    expect(screen.queryByRole('button', { name: 'Nice' })).toBeNull();
  });

  it('moves on with Next badge and closes with Nice on the last one', () => {
    const onClose = vi.fn();
    render(<NewBadgePopup badges={two} onClose={onClose} />);
    fireEvent.click(screen.getByRole('button', { name: 'Next badge' }));

    expect(screen.getByText('New badge · 2 of 2')).toBeDefined();
    expect(screen.getByRole('heading', { name: 'Reached +1,000' })).toBeDefined();
    expect(screen.getByText('Your total score reached +1,000 points.')).toBeDefined();
    expect(screen.queryByRole('button', { name: 'Next badge' })).toBeNull();
    expect(onClose).not.toHaveBeenCalled();

    fireEvent.click(screen.getByRole('button', { name: 'Nice' }));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it('names the hand for a legendary badge, and a single badge goes straight to Nice', () => {
    render(<NewBadgePopup badges={[{ key: WONDERS, handName: 'Thirteen Wonders' }]} onClose={() => {}} />);
    expect(screen.getByText('New badge · 1 of 1')).toBeDefined();
    expect(screen.getByRole('heading', { name: 'Thirteen Wonders' })).toBeDefined();
    expect(screen.getByText('You won Thirteen Wonders.')).toBeDefined();
    expect(screen.getByRole('button', { name: 'Nice' })).toBeDefined();
  });

  it('names the hand for a rare or uncommon badge too', () => {
    render(<NewBadgePopup badges={[{ key: 'uncommon_x', handName: 'Zi Mo' }]} onClose={() => {}} />);
    expect(screen.getByRole('heading', { name: 'Zi Mo' })).toBeDefined();
    expect(screen.getByText('You won Zi Mo.')).toBeDefined();
  });

  it('puts focus on the heading, not on a button, when it opens', () => {
    render(<NewBadgePopup badges={two} onClose={() => {}} />);
    expect(document.activeElement).toBe(screen.getByRole('heading', { name: '100 games' }));
  });

  /** Focused from code only (tabIndex -1, never a Tab stop), so it draws no focus outline. */
  it('draws no focus outline on the heading it focuses', () => {
    render(<NewBadgePopup badges={two} onClose={() => {}} />);
    expect(screen.getByRole('heading', { name: '100 games' }).className.split(' ')).toContain('focus:outline-none!');
  });

  it('keeps Tab inside the dialog', () => {
    render(<NewBadgePopup badges={two} onClose={() => {}} />);
    const link = screen.getByRole('link', { name: 'Choose where it shows' });
    const next = screen.getByRole('button', { name: 'Next badge' });
    const dialog = screen.getByRole('dialog');

    fireEvent.keyDown(dialog, { key: 'Tab' });
    expect(document.activeElement).toBe(next);
    link.focus();
    fireEvent.keyDown(dialog, { key: 'Tab' });
    expect(document.activeElement).toBe(next);
    fireEvent.keyDown(dialog, { key: 'Tab', shiftKey: true });
    expect(document.activeElement).toBe(link);
  });

  it('closes on Escape and on a press on the backdrop, but not on a press inside', () => {
    const onClose = vi.fn();
    render(<NewBadgePopup badges={two} onClose={onClose} />);
    fireEvent.mouseDown(screen.getByRole('dialog'));
    expect(onClose).not.toHaveBeenCalled();
    fireEvent.mouseDown(screen.getByTestId('new-badge-backdrop'));
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(screen.getByRole('dialog'), { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  // Focus is usually on <body> (the result arrived by realtime, nobody tapped anything), so
  // Escape has to work from outside the dialog as well, and only while the pop-up is up.
  it('closes on Escape pressed anywhere on the page, and stops listening once gone', () => {
    const onClose = vi.fn();
    const { unmount } = render(<NewBadgePopup badges={two} onClose={onClose} />);
    (document.activeElement as HTMLElement | null)?.blur();
    fireEvent.keyDown(document.body, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(1);
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
    unmount();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(onClose).toHaveBeenCalledTimes(2);
  });

  describe('where focus goes when it closes', () => {
    function Harness({ target, open }: { target: 'card' | 'none'; open: boolean }) {
      return (
        <>
          {target === 'card' ? <h2 tabIndex={-1} data-testid="target">New badges at this table</h2> : null}
          <button type="button">Opener</button>
          {open ? (
            <NewBadgePopup badges={two} onClose={() => {}}
              returnFocusTo={() => document.querySelector<HTMLElement>('[data-testid="target"]')} />
          ) : null}
        </>
      );
    }

    it('goes to the place it names, not back to <body>', () => {
      const { rerender } = render(<Harness target="card" open />);
      rerender(<Harness target="card" open={false} />);
      expect(document.activeElement).toBe(screen.getByTestId('target'));
    });

    it('falls back to the opener when that is still on the page', () => {
      const { rerender } = render(<Harness target="none" open={false} />);
      screen.getByRole('button', { name: 'Opener' }).focus();
      rerender(<Harness target="none" open />);
      rerender(<Harness target="none" open={false} />);
      expect(document.activeElement).toBe(screen.getByRole('button', { name: 'Opener' }));
    });

    it('does not try to focus an opener that has left the page', () => {
      const gone = document.createElement('button');
      document.body.appendChild(gone);
      gone.focus();
      const focus = vi.spyOn(gone, 'focus');
      const { unmount } = render(<NewBadgePopup badges={two} onClose={() => {}} />);
      gone.remove();
      unmount();
      expect(focus).not.toHaveBeenCalled();
    });
  });
});
