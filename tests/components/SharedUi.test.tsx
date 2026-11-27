import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { ActionLink, BrandMark, Button, LiveRegion, PageHeader, PlayerRow, StatusMessage } from '../../src/components/ui';

afterEach(cleanup);

describe('Refined Tile Club primitives', () => {
  it('gives the brand tile one accessible RVMJ name', () => {
    render(<BrandMark />);
    expect(screen.getByRole('img', { name: 'RVMJ' })).toBeDefined();
  });

  it('locks a busy action and announces its operation', () => {
    const onClick = vi.fn();
    render(<Button busy busyLabel="Checking counts…" onClick={onClick}>Check all counts</Button>);
    const button = screen.getByRole('button', { name: 'Checking counts…' }) as HTMLButtonElement;
    expect(button.disabled).toBe(true);
    expect(button.getAttribute('aria-busy')).toBe('true');
    fireEvent.click(button);
    expect(onClick).not.toHaveBeenCalled();
  });

  it('gives button-shaped actions a 44px minimum width', () => {
    render(<><Button>Save</Button><ActionLink href="/review">Review</ActionLink></>);
    expect(screen.getByRole('button', { name: 'Save' }).className.split(' ')).toContain('min-w-11');
    expect(screen.getByRole('link', { name: 'Review' }).className.split(' ')).toContain('min-w-11');
  });

  it('uses the approved surface token for filled-action text', () => {
    render(<><Button>Save</Button><ActionLink href="/delete" variant="destructive">Delete</ActionLink></>);
    expect(screen.getByRole('button', { name: 'Save' }).className.split(' ')).toContain('text-surface');
    expect(screen.getByRole('link', { name: 'Delete' }).className.split(' ')).toContain('text-surface');
  });

  it('names a seat and marks the local player in words', () => {
    render(<PlayerRow seat="E" name="Bryan" isMe trailing={<span>+120</span>} />);
    expect(screen.getByText('East')).toBeDefined();
    expect(screen.getByText('Bryan (you)')).toBeDefined();
    expect(screen.getByText('+120')).toBeDefined();
  });

  it('draws a row without extras exactly as before', () => {
    const { container } = render(<PlayerRow seat="E" name="Bryan" isMe trailing={<span>+120</span>} />);
    expect(container.innerHTML).toBe(
      '<li class="flex min-h-16 items-center gap-3 border-b border-divider py-2 last:border-b-0">'
      + '<span class="inline-flex size-11 shrink-0 items-center justify-center rounded-[10px] border-2 border-ink bg-cobalt-soft text-sm font-extrabold" aria-label="East">E</span>'
      + '<div class="min-w-0 flex-1"><p class="truncate font-bold text-ink">Bryan (you)</p><p class="text-xs text-muted">East</p></div>'
      + '<div class="shrink-0"><span>+120</span></div></li>',
    );
  });

  it('puts an extra beside the name, on the name line', () => {
    render(<PlayerRow seat="E" name="Bryan" nameExtra={<span>badges</span>} />);
    const nameLine = screen.getByText('Bryan').parentElement!.parentElement!;
    expect(nameLine.contains(screen.getByText('badges'))).toBe(true);
    expect(nameLine.contains(screen.getByText('East'))).toBe(false);
  });

  // On a 375px phone three or more 32px badges used to squeeze the name to nothing. The name
  // now never gives up width to the badges; the badge group drops to a line of its own instead.
  it('wraps the extras under the name rather than squeezing the name', () => {
    render(<PlayerRow seat="E" name="Bryan" nameExtra={<span>badges</span>} />);
    const name = screen.getByText('Bryan').parentElement!;
    const group = screen.getByText('badges').parentElement!;
    const line = name.parentElement!;
    expect(line).toBe(group.parentElement);
    expect(line.className.split(' ')).toEqual(expect.arrayContaining(['flex', 'flex-wrap']));
    expect(name.className.split(' ')).toEqual(expect.arrayContaining(['shrink-0', 'max-w-full']));
    expect(name.className.split(' ')).not.toContain('min-w-0');
    expect(group.className.split(' ')).toEqual(expect.arrayContaining(['flex-wrap', 'max-w-full']));
  });

  it('uses alert semantics only for failures', () => {
    const { rerender } = render(<StatusMessage tone="warning">Recount the $10 chips.</StatusMessage>);
    expect(screen.getByRole('status')).toBeDefined();
    rerender(<StatusMessage tone="error">Could not reach the table.</StatusMessage>);
    expect(screen.getByRole('alert')).toBeDefined();
  });

  it.each([
    ['info', 'Info'],
    ['success', 'Success'],
    ['warning', 'Warning'],
    ['error', 'Error'],
  ] as const)('gives the %s status a visible non-colour cue', (tone, cue) => {
    render(<StatusMessage tone={tone} title="Count update">Review the table.</StatusMessage>);
    expect(screen.getByText(cue)).toBeDefined();
    expect(screen.getByText('Count update')).toBeDefined();
  });

  it('mounts a live region before its message changes', () => {
    const { container, rerender } = render(<LiveRegion tone="error" />);
    const region = container.querySelector('[aria-live="assertive"]');
    expect(region?.textContent).toBe('');
    rerender(<LiveRegion tone="error" message="Could not reach the table." />);
    expect(container.querySelector('[aria-live="assertive"]')).toBe(region);
    expect(region?.textContent).toContain('Could not reach the table.');
  });

  // The final result screen needs an exit in the corner the thumb already reaches for. Putting it
  // on the title row mirrors FullScreenPanel's header (title left, action right) rather than
  // inventing a second convention for the same gesture.
  it('places a trailing action on the same row as the title', () => {
    render(<PageHeader title="Final result" trailing={<ActionLink href="/">Leaderboard</ActionLink>} />);

    const heading = screen.getByRole('heading', { name: 'Final result' });
    const link = screen.getByRole('link', { name: 'Leaderboard' });
    expect(heading.parentElement?.contains(link)).toBe(true);
    expect(heading.parentElement?.className.split(' ')).toContain('justify-between');
  });

  it('leaves the title row alone when there is no trailing action', () => {
    render(<PageHeader title="Table setup" description="Deal each player this stack." />);

    expect(screen.getByRole('heading', { name: 'Table setup' })).toBeDefined();
    expect(screen.getByText('Deal each player this stack.')).toBeDefined();
    expect(screen.queryByRole('link')).toBeNull();
  });

  it('makes the title focusable from code only when asked to', () => {
    const ref = { current: null as HTMLHeadingElement | null };
    const { rerender } = render(<PageHeader title="Final result" />);
    expect(screen.getByRole('heading', { name: 'Final result' }).hasAttribute('tabindex')).toBe(false);
    expect(screen.getByRole('heading', { name: 'Final result' }).className).not.toContain('focus:outline-none!');
    rerender(<PageHeader title="Final result" titleRef={ref} />);
    const heading = screen.getByRole('heading', { name: 'Final result' });
    expect(ref.current).toBe(heading);
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(heading.className.split(' ')).toContain('focus:outline-none!');
    heading.focus();
    expect(document.activeElement).toBe(heading);
  });
});
