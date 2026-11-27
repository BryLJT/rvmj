import { afterEach, describe, expect, it } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { createRef } from 'react';
import { NewBadgesCard } from '../../src/app/game/[id]/NewBadgesCard';

afterEach(cleanup);

describe('NewBadgesCard', () => {
  /** The pop-up hands focus back to this heading; it is never a Tab stop, so it draws no outline. */
  it('takes focus from code on its heading without a focus outline', () => {
    const ref = createRef<HTMLHeadingElement>();
    render(<NewBadgesCard players={[{ playerId: 'p1', name: 'Ah Seng' }]}
      byPlayer={{ p1: [{ key: 'games_50', handName: null }] }} headingRef={ref} />);
    const heading = screen.getByRole('heading', { name: 'New badges at this table' });
    expect(ref.current).toBe(heading);
    expect(heading.getAttribute('tabindex')).toBe('-1');
    expect(heading.className.split(' ')).toContain('focus:outline-none!');
  });
});
