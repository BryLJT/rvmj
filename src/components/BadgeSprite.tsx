import type { CSSProperties } from 'react';
import { badgeArt } from '../lib/badge-art';

type Props = { badgeKey: string; handName?: string | null; size: 32 | 64 | 128; label: string };

/**
 * One animated 8-bit badge. Server-safe: the strip is a background image stepped through by the
 * shared `badge-run` keyframes in globals.css, so no script runs per badge. Reduced motion holds
 * the art's `restFrame` (the finished picture) via `--badge-rest`. Sizes are whole multiples of the 32 px art, so pixels stay square.
 */
export function BadgeSprite({ badgeKey, handName, size, label }: Props) {
  const art = badgeArt(badgeKey, handName);
  const stripWidth = art.frames * size;
  const style = {
    width: `${size}px`,
    height: `${size}px`,
    backgroundImage: `url(${art.src})`,
    backgroundSize: `${stripWidth}px ${size}px`,
    backgroundRepeat: 'no-repeat',
    '--badge-shift': `-${stripWidth}px`,
    '--badge-steps': String(art.frames),
    '--badge-duration': `${art.durationMs}ms`,
    '--badge-rest': `-${art.restFrame * size}px`,
  } as CSSProperties;
  return (
    <span
      role="img"
      aria-label={label}
      className="badge-sprite inline-block shrink-0 [image-rendering:pixelated]"
      style={style}
    />
  );
}
