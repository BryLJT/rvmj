import { afterEach, describe, it, expect } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { BadgeSprite } from '../../src/components/BadgeSprite';
import { badgeLabel } from '../../src/lib/badge-art';

describe('BadgeSprite', () => {
  afterEach(cleanup);

  it('is one named picture, so a screen reader says what the badge is', () => {
    render(<BadgeSprite badgeKey="games_100" size={32} label="100 games" />);
    expect(screen.getByRole('img', { name: '100 games' })).toBeDefined();
  });

  it('scales the whole strip to the size and hands the animation its frame maths', () => {
    render(<BadgeSprite badgeKey="games_100" size={64} label="100 games" />);
    const el = screen.getByRole('img');
    expect(el.style.width).toBe('64px');
    expect(el.style.height).toBe('64px');
    // 16 frames × 64 px wide, one frame tall.
    expect(el.style.backgroundSize).toBe('1024px 64px');
    expect(el.style.backgroundImage).toContain('/badges/games-100.png');
    expect(el.style.getPropertyValue('--badge-shift')).toBe('-1024px');
    expect(el.style.getPropertyValue('--badge-steps')).toBe('16');
    expect(el.style.getPropertyValue('--badge-duration')).toBe('2000ms');
  });

  it('keeps pixel art crisp at every size and uses the shared CSS animation', () => {
    render(<BadgeSprite badgeKey="winnings_500" size={128} label="Reached +500" />);
    const el = screen.getByRole('img');
    expect(el.className).toContain('[image-rendering:pixelated]');
    expect(el.className).toContain('badge-sprite');
    // 8 frames × 128 px.
    expect(el.style.getPropertyValue('--badge-shift')).toBe('-1024px');
    expect(el.style.getPropertyValue('--badge-steps')).toBe('8');
    expect(el.style.getPropertyValue('--badge-duration')).toBe('1000ms');
  });

  it('hands reduced motion the finished frame to rest on', () => {
    render(<BadgeSprite badgeKey="games_50" size={64} label="50 games" />);
    // Frame 15 of 16 × 64 px: the calendar showing 50, not 49.
    expect(screen.getByRole('img').style.getPropertyValue('--badge-rest')).toBe('-960px');
    cleanup();
    render(<BadgeSprite badgeKey="winnings_500" size={32} label="Reached +500" />);
    expect(screen.getByRole('img').style.getPropertyValue('--badge-rest')).toBe('-224px');
  });

  it('shows the generic legendary strip for a hand with no art yet, never nothing', () => {
    // A made-up hand on purpose: every real legendary hand now has its own art.
    render(<BadgeSprite badgeKey="legendary_99" handName="Zz Fictional Test Hand" size={32} label="Zz Fictional Test Hand" />);
    expect(screen.getByRole('img').style.backgroundImage).toContain('/badges/legendary-generic.png');
  });
});

describe('badgeLabel', () => {
  it('names games, winnings with a thousands comma, legendary by hand, anything else as Badge', () => {
    expect(badgeLabel('games_100')).toBe('100 games');
    expect(badgeLabel('winnings_500')).toBe('Reached +500');
    expect(badgeLabel('winnings_1000')).toBe('Reached +1,000');
    expect(badgeLabel('winnings_1500')).toBe('Reached +1,500');
    expect(badgeLabel('legendary_x', 'All Green')).toBe('All Green');
    expect(badgeLabel('legendary_x')).toBe('Badge');
    expect(badgeLabel('rare_x', 'Pure Suit')).toBe('Pure Suit');
    expect(badgeLabel('uncommon_x', 'Zi Mo')).toBe('Zi Mo');
    expect(badgeLabel('rare_x')).toBe('Badge');
    expect(badgeLabel('mystery')).toBe('Badge');
  });
});
