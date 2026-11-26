# Achievement Badges Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Players earn 18 animated 8-bit badges from their game history, show up to 5 on the Regular Total score and Pts per game boards, arrange them in Settings, and see new ones on the match result screen.

**Architecture:** Badges are never stored. One migration (`0022`) adds SQL functions that work them out from ended Regular games and notable wins, plus one table for each player's chosen slots. The app reads them through the service role like every other board, and draws each badge as a CSS sprite strip from `public/badges/`.

**Tech Stack:** Next.js 16 (App Router, server components and server actions), Supabase Postgres (plpgsql, `security definer`, service-role reads), Vitest + Testing Library, the project's real-PostgreSQL harness `tests/database/run-migrations.sh`, Python 3 + Pillow for the art scripts.

**Spec:** `docs/superpowers/specs/2026-11-26-achievement-badges-design.md` (approved 2026-11-26). Read it before any task.

## Global Constraints

- Only `games.status = 'ended'` and `games.variant = 'regular'` count. 8 Fei never earns or shows a badge.
- Steps: games 50, 100, 150, 200; winnings 500, 1000, 1500, 2000 (points, running Total score, keep once reached).
- Legendary = `notable_hands.rarity = 'legendary'`, the player is `notable_claims.player_id`, matched through `notable_claim_types`.
- Badge keys: `games_50`, `games_100`, `games_150`, `games_200`, `winnings_500`, `winnings_1000`, `winnings_1500`, `winnings_2000`, `legendary_<notable_hands.id>`.
- Automatic slots: every legendary badge (by hand name, then id), then the top winnings step only, then the top games step only; at most 5; leftovers empty.
- A saved arrangement is exactly 5 entries (a key or null), overrides automatic, and keeps its empty slots. A saved key that is no longer earned shows as empty.
- Badge line only on `board` `lifetime` (Total score) and `form` (Pts per game), Regular variant only. Never on Notable wins or any 8 Fei board.
- Sizes 32 / 64 / 128 px only; `image-rendering: pixelated`; `prefers-reduced-motion: reduce` shows frame 1 only.
- Every new SQL function: `security definer`, `set search_path = public`, execute for `service_role, postgres` only, asserted at the foot of the migration like `0021`. No browser role gets anything.
- Migrations `0001`-`0021` are never edited. The new app must not be pushed before `0022` is on hosted. Ping Bryan BEFORE any hosted database step so he can switch to his phone hotspot.
- No new npm or Python dependencies. Do not download anything.
- Copy rules for words on screen, verbatim from the mockup: "New badges at this table", "New badge · 1 of 2", "Next badge", "Nice", "Choose where it shows", "Your badges", "Your 5 slots", "Automatic", "Your order", "Empty this slot", "Cancel", "Go back to automatic", "Earned", "Not earned yet", "Not won yet", "Showing", "In slot N", "Not shown".

## Review Focus

1. A player with NO regular games (or only 8 Fei games) on a board: no badge line, no extra row height, no error.
2. The badge read fails (network, missing function on an old database): boards, Settings and the result screen still render; badges are simply absent and the failure is logged.
3. A match reopened within the hour: on every phone the result screen must stop showing that match's badges, and the pop-up must not fire again for an unchanged re-end on a phone that did not see it end.
4. A saved slot whose badge was later removed by an undo: the slot reads empty on the board and in Settings, and saving again must not be refused because of that stale key.
5. Two winnings steps crossed in ONE game (e.g. +400 to +1,100): both `winnings_500` and `winnings_1000` are earned at that game and both are announced.

Tests for each are named in the owning task (1: Tasks 2, 4; 2: Tasks 4, 5, 6; 3: Task 6; 4: Tasks 2, 5; 5: Task 2).

---

### Task 1: Badge art into the repo, and the art catalogue

**Files:**
- Create: `scripts/badges/sprites.py`, `scripts/badges/sprites2.py`, `scripts/badges/sprites3.py` (copied from `/Users/bryan/orca/workspaces/RVMJ/badge-art/badge-art/tools/`)
- Create: `scripts/badges/render.py`
- Create: `public/badges/*.png` (generated)
- Create: `src/lib/badge-art.ts`
- Test: `tests/badge-art.test.ts`

**Interfaces:**
- Produces: `type BadgeArt = { src: string; frames: number; durationMs: number }`; `badgeArt(key: string, handName?: string | null): BadgeArt`; `GENERIC_LEGENDARY: BadgeArt`.

- [ ] **Step 1: Copy the three scripts** into `scripts/badges/` unchanged. Confirm: `python3 -I scripts/badges/sprites2.py /tmp/x && cmp /tmp/x/calendar.png /Users/bryan/orca/workspaces/RVMJ/badge-art/badge-art/approved/calendar.png` prints nothing.

- [ ] **Step 2: Write `scripts/badges/render.py <out_dir>`.** It renders ONE strip per badge (height 32, width frames × 32) using `sprites2.sheet([fn], frames, path)`:
  `games-50.png` … `games-200.png` from `sprites2.calendar('49','50')` etc. (16 frames); `winnings-500.png` from `t500`, `winnings-1000.png` from `t1k`, `winnings-1500.png` from `t15k`, `winnings-2000.png` from `t2k` (8 frames); `legendary-thirteen-wonders.png` from `sprites3.c_name_rack` (16 frames); `legendary-generic.png` (16 frames): a new function `generic_legendary(c, f)` drawing a gold-edged ivory tile (`c.box(9, 4, 14, 24, 'W')`, `'Y'` edge) with a sparkle walking its four corners. It deletes the `_x4.png` files it does not need in `public/`. Run it into `public/badges/` and LOOK at each PNG enlarged before continuing.

- [ ] **Step 3: Write the failing test `tests/badge-art.test.ts`:**
  - `every catalogue strip exists and is frames × 32 wide`: for each key in the art table, read the PNG header from `public` (bytes 16-23, big-endian width and height) and assert `width === frames * 32 && height === 32`.
  - `badgeArt('games_100').src === '/badges/games-100.png'` and `.frames === 16`, `.durationMs === 2000`; `badgeArt('winnings_1000').frames === 8`, `.durationMs === 1000`.
  - `badgeArt('legendary_x', 'Thirteen Wonders').src === '/badges/legendary-thirteen-wonders.png'`.
  - `badgeArt('legendary_x', 'Nine Gates')` and `badgeArt('legendary_x', null)` both equal `GENERIC_LEGENDARY`.
  - `badgeArt('nonsense')` equals `GENERIC_LEGENDARY` (never throws, never undefined).

- [ ] **Step 4: Run** `npx vitest run tests/badge-art.test.ts`. Expected: FAIL (module missing).

- [ ] **Step 5: Implement `src/lib/badge-art.ts`.** Ladder art keyed by badge key; legendary art keyed by hand NAME (`'Thirteen Wonders'`), because `notable_hands.id` differs between databases. This file is the ONE place the look lives (spec 7.1); the 9 new legendary strips will be added here later by name.

- [ ] **Step 6: Run** the test. Expected: PASS.

- [ ] **Step 7: Commit** `scripts/badges public/badges src/lib/badge-art.ts tests/badge-art.test.ts` with `feat: badge art and catalogue`.

### Task 2: Migration 0022 and its database proofs

**Files:**
- Create: `supabase/migrations/0022_achievement_badges.sql`
- Create: `tests/database/badge_cases.sql`
- Modify: `tests/database/run-migrations.sh` (add `apply <shape> 0022_achievement_badges.sql` after every `0021` line: 7 places, lines 135, 183, 226, 267, 418, 482, 632; add the cases file and role probes after the `0021` block at line 771)

**Interfaces:**
- Produces (all `public`, service role only):
  - `player_badges(p_player_ids uuid[]) returns table(player_id uuid, badge_key text, hand_name text, earned_game_id uuid, earned_at timestamptz)`: every badge each player has earned, with the game that earned it. `hand_name` is null for ladder badges.
  - `displayed_badges(p_player_ids uuid[]) returns table(player_id uuid, slot int, badge_key text, hand_name text)`: what each row shows, `slot` 1-5, only filled slots returned.
  - `badge_progress(p_player_id uuid) returns table(games_played int, best_total int)`.
  - `match_badges(p_game_id uuid) returns table(player_id uuid, badge_key text, hand_name text)`: badges whose earning game is `p_game_id`; empty unless that game is ended and Regular.
  - `set_badge_slots(p_player_id uuid, p_slots text[]) returns void`: `p_slots` null deletes the saved arrangement (automatic).
  - Table `player_badge_slots(player_id uuid primary key references players(id) on delete cascade, slots text[] not null check (cardinality(slots) = 5), updated_at timestamptz not null default now())`, RLS on, no policies, no browser grants.

- [ ] **Step 1: Write `tests/database/badge_cases.sql`** in the style of `win_edit_cases.sql` (own schema `badge_test`, `assert_true`, `refusal`, ids prefixed `40000000-…`). Fixtures: players A, B, C, D; one table; ended Regular games built with explicit `ended_at` and `final_total`. Assertions, each one `assert_true` with a message:
  - `games_50` is earned by a player at exactly their 50th ended Regular game (`earned_game_id` = that game); 49 games earns nothing.
  - Ended 8 Fei games and non-ended games count for nothing (a player with 60 games of which 15 are fei has no `games_50`).
  - Keep once reached: A reaches +520 then drops to +100; A has `winnings_500`, not `winnings_1000`.
  - Two steps in one game: B goes from +400 to +1,100 in one game; `winnings_500` and `winnings_1000` both have that `earned_game_id`, and `match_badges` of that game returns both for B.
  - Ties: two games with equal `ended_at` are ordered by game id for the running total.
  - Legendary: a claim with labels {legendary hand, an uncommon hand} on an ended Regular game earns `legendary_<id>` with `hand_name` = the legendary hand's name; the same claim on a fei game earns nothing; a claim on an active game earns nothing.
  - Undo: after `delete_notable_win`, the legendary badge is gone; after `update_notable_win_hands` to uncommon-only, it is gone; after setting the earning game back to `status = 'active'` (what `reopen_game` does), every badge whose `earned_game_id` was that game is gone or moves to a later game.
  - Automatic order: C with legendary hands named 'All Green' and 'Nine Gates', `winnings_500` and `winnings_1000`, `games_50` gets slots 1-4 = `legendary_<All Green>`, `legendary_<Nine Gates>`, `winnings_1000`, `games_50`; no slot 5 row. A player with nothing gets no rows. A player with 6 legendary badges gets 5 legendary rows only.
  - Saved slots: D saves `[winnings_500, null, games_50, null, null]`; `displayed_badges` returns slot 1 and slot 3 only. After D's `winnings_500` stops being earned, slot 1 disappears and `set_badge_slots` with that same array is NOT refused (a stale key the player already had saved is cleared to null on write, not rejected).
  - `set_badge_slots` refuses: a key the player has not earned (`badge not earned`), a duplicate key (`badge placed twice`), an array of length 4 or 6 (`five slots expected`), a player that does not exist (`no such player`). `set_badge_slots(D, null)` removes D's row, after which D is automatic again.
  - `badge_progress(A)` = (games played, best running total) matching the fixtures.

- [ ] **Step 2: Wire it into `run-migrations.sh`** (apply lines and, after line 773, the cases file on `rvmj_races` plus `assert_function_execute_denied_as` for `anon` and `authenticated` on all five functions and an `assert` that both roles are denied `select` on `player_badge_slots`). Run `bash tests/database/run-migrations.sh`. Expected: FAIL at `apply … 0022` (file missing).

- [ ] **Step 3: Write the migration `0022_achievement_badges.sql`.** `begin; … commit;`, header comment in the style of 0021 explaining approach A. Algorithm the signatures do not determine, for `player_badges`:

```sql
with g as (
  select gp.player_id, g.id as game_id, g.ended_at,
         row_number() over w as n,
         sum(coalesce(gp.final_total, 0)) over w as running
  from game_players gp
  join games g on g.id = gp.game_id and g.status = 'ended' and g.variant = 'regular'
  where gp.player_id = any(p_player_ids)
  window w as (partition by gp.player_id order by g.ended_at, g.id
               rows between unbounded preceding and current row)
)
-- games_<s>: the row where n = s.  winnings_<s>: the first row (by ended_at, game_id) where running >= s.
-- legendary_<hand id>: the first ended regular game (by ended_at, game id) holding a claim by the player
-- whose notable_claim_types include a hand with rarity 'legendary'.
```

  `displayed_badges`: if a `player_badge_slots` row exists, return its entries that are still in `player_badges` with their array position; else the automatic rule from Global Constraints. `set_badge_slots`: lock the player's row (`for update` on `players`), validate in the order of the refusal messages above, null out stale keys that are not earned but were already in the saved row, upsert. Foot: the 0021-style `do $$` assertion over all five functions, plus an assertion that `anon` and `authenticated` hold no privilege on `player_badge_slots`.

- [ ] **Step 4: Run** `bash tests/database/run-migrations.sh`. Expected: `Database migration, permission, preflight, and lock-race verification passed.` Then break it on purpose once (change `>= s` to `> s`), confirm the harness fails on the exact-step case, restore, re-run green.

- [ ] **Step 5: Commit** the migration, cases file and harness change: `feat(db): achievement badges worked out from game history (0022)`.

### Task 3: The badge picture component

**Files:**
- Create: `src/components/BadgeSprite.tsx`
- Modify: `src/app/globals.css` (one keyframes rule and the reduced-motion rule)
- Test: `tests/components/BadgeSprite.test.tsx`

**Interfaces:**
- Consumes: `badgeArt` (Task 1).
- Produces: `BadgeSprite({ badgeKey, handName, size, label }: { badgeKey: string; handName?: string | null; size: 32 | 64 | 128; label: string })`, a server-safe component (no hooks).
- Produces: `badgeLabel(key: string, handName?: string | null): string` in `src/lib/badge-art.ts`: `'100 games'`, `'Reached +1,000'`, or the hand name; unknown → `'Badge'`.

- [ ] **Step 1: Failing tests:** renders `role="img"` with `aria-label` = label; at size 64 for `games_100` the inline style has `width: 64px`, `height: 64px`, `background-size: 1024px 64px` (16 frames × 64), and CSS variables `--badge-shift: -1024px`, `--badge-steps: 16`, `--badge-duration: 2000ms`; `image-rendering` pixelated class present; unknown legendary renders the generic strip. `badgeLabel('winnings_1500') === 'Reached +1,500'`, `badgeLabel('legendary_x','All Green') === 'All Green'`.
- [ ] **Step 2: Run** `npx vitest run tests/components/BadgeSprite.test.tsx`. Expected: FAIL.
- [ ] **Step 3: Implement** with one shared keyframes `badge-run` in `globals.css` animating `background-position-x` from `0` to `var(--badge-shift)` with `steps(var(--badge-steps))`; `@media (prefers-reduced-motion: reduce) { .badge-sprite { animation: none } }`.
- [ ] **Step 4: Run** the test. Expected: PASS.
- [ ] **Step 5: Commit** `feat: animated badge sprite`.

### Task 4: Badges on the leaderboard rows

**Files:**
- Modify: `src/components/BoardRow.tsx` (new optional prop `badges`)
- Modify: `src/app/page.tsx` (read `displayed_badges` for the rows on the Regular `lifetime` and `form` boards)
- Create: `src/lib/badges.ts` (`type ShownBadge = { key: string; handName: string | null }`, `readDisplayedBadges(playerIds: string[]): Promise<Map<string, ShownBadge[]>>`)
- Test: `tests/components/BoardRow.test.tsx`, `tests/components/HomeBoards.test.tsx`

**Interfaces:**
- Consumes: `BadgeSprite`, `badgeLabel` (Task 3); SQL `displayed_badges` (Task 2).
- Produces: `readDisplayedBadges` (also used by Task 5); `BoardRow` prop `badges?: ShownBadge[]`.

- [ ] **Step 1: Failing tests.** BoardRow: with 2 badges renders a list `aria-label="Badges"` holding 2 images after the context line; with `[]` or no prop renders no badge list (row markup identical to today). HomeBoards (extend its Supabase mock with `rpc('displayed_badges')`): Regular Total score and Pts per game rows show badges; `board=skill` never calls `displayed_badges`; `game=fei` never calls it; when the rpc returns an error the board still renders all rows with no badges and `console.error` is called with `'[badges]'`.
- [ ] **Step 2: Run** both test files. Expected: FAIL.
- [ ] **Step 3: Implement.** `readDisplayedBadges` makes ONE rpc for the page's player ids (never one per row) and returns an empty map on any error after logging `[badges]`. In `page.tsx`, start it after `rowsPromise` resolves only when `variant === DEFAULT_VARIANT && (board === 'lifetime' || board === 'form')`.
- [ ] **Step 4: Run** the tests, then the whole suite `npx vitest run`. Expected: PASS.
- [ ] **Step 5: Commit** `feat: badge line on Total score and Pts per game`.

### Task 5: "Your badges" in Settings

**Files:**
- Create: `src/lib/actions/badges.ts`
- Create: `src/app/account/BadgeSlots.tsx` (client)
- Modify: `src/app/account/page.tsx` (render `<BadgeSlots>` between the house box / rename form and `GameHistory`)
- Test: `tests/actions/badges.test.ts`, `tests/components/BadgeSlots.test.tsx`

**Interfaces:**
- Consumes: SQL `player_badges`, `displayed_badges`, `badge_progress`, `set_badge_slots`; `BadgeSprite`, `badgeLabel`.
- Produces: `getMyBadges(): Promise<MyBadges | { status: 'expired' | 'failed' }>` where `MyBadges = { status: 'ok'; earned: ShownBadge[]; legendaryCatalogue: { key: string; handName: string }[]; saved: (string | null)[] | null; displayed: (ShownBadge | null)[]; progress: { gamesPlayed: number; bestTotal: number } }`; `saveBadgeSlots(slots: (string | null)[] | null): Promise<{ status: 'saved' | 'expired' | 'invalid' | 'failed' }>`.

- [ ] **Step 1: Failing action tests** (mock like `tests/actions/account.test.ts`): signed out → `expired`; the user id always comes from the session, never an argument; `saveBadgeSlots(null)` calls `set_badge_slots` with `p_slots: null`; an rpc error whose message is one of the four refusals → `invalid`; any other error → `failed`; `getMyBadges` lists all 4 games steps, all 4 winnings steps and every legendary hand in `legendaryCatalogue`, with `displayed` padded to 5 entries.
- [ ] **Step 2: Failing component tests:** preview row shows the displayed badges; label reads `Automatic` when `saved` is null and `Your order` otherwise; tap slot 2 then an earned badge → `saveBadgeSlots` called with that badge at index 1; tap a badge then a filled slot holding another badge → the two swap; "Empty this slot" sets null; "Go back to automatic" calls `saveBadgeSlots(null)`; not-earned badges are not buttons and show `36 more games` (gamesPlayed 114 vs 150), `Best so far +1,267`, `Not won yet`; a failed save shows an error line and restores the previous arrangement; an earned list that is empty shows the slots empty and the not-earned list only.
- [ ] **Step 3: Run** both files. Expected: FAIL.
- [ ] **Step 4: Implement.** Every change saves at once (no Save button; Alfred's call, matches the mockup). While a save is in flight the controls are disabled. Moving from automatic to a custom order starts from the currently displayed 5.
- [ ] **Step 5: Run** both files and the whole suite. Expected: PASS.
- [ ] **Step 6: Commit** `feat: choose and order badges in Settings`.

### Task 6: New badges on the match result screen

**Files:**
- Modify: `src/lib/actions/badges.ts` (add `getMatchBadges`)
- Create: `src/app/game/[id]/NewBadgesCard.tsx`, `src/app/game/[id]/NewBadgePopup.tsx`
- Modify: `src/app/game/[id]/ChipLive.tsx` (ended view), `src/components/ui.tsx` (`PlayerRow` optional `nameExtra?: ReactNode` rendered beside the name)
- Test: `tests/components/ChipLive.test.tsx`, `tests/components/NewBadgePopup.test.tsx`, `tests/actions/badges.test.ts`

**Interfaces:**
- Consumes: SQL `match_badges`; `BadgeSprite`, `badgeLabel`.
- Produces: `getMatchBadges(gameId: string): Promise<{ status: 'ok'; byPlayer: Record<string, ShownBadge[]> } | { status: 'expired' | 'failed' }>`.

- [ ] **Step 1: Failing tests.**
  - Action: signed out → `expired`; groups rows by `player_id`; rpc error → `failed`.
  - ChipLive (ended, finals read): each player with badges gets them at 32 px beside the name in the score list; a card titled `New badges at this table` appears AFTER the score list, grouped by player name, badges at 64 px; no badges at all → no card and no extra markup; `getMatchBadges` failing → the result screen renders exactly as today.
  - Pop-up appears only when this mount saw `status` go from `active` to `ended` AND the viewer has badges: shows `New badge · 1 of 2`, the badge at 128 px, `Next badge`, then `Nice`; after `Nice` it is gone and the card is visible. Mounting directly on an ended game shows no pop-up. A viewer with no badges never sees it.
  - Reopen: when the fresh read goes back to `active`, the card and the small badges disappear (badges are cleared with `finals`).
- [ ] **Step 2: Run** the files. Expected: FAIL.
- [ ] **Step 3: Implement.** Fetch `getMatchBadges` in the same place `finals` is set (ChipLive around line 141), clear it wherever `finals` is cleared. Track "saw it end" with a ref set when a read moves the status from `active` to `ended`. The pop-up is a dialog with focus trapped like `GameChoiceDialog`. Remove the stale words "All four players confirmed." from the Game locked message while touching it (spec 5.3 mockup; untrue since 0007).
- [ ] **Step 4: Run** the files and the whole suite. Expected: PASS.
- [ ] **Step 5: Commit** `feat: announce new badges on the match result screen`.

### Task 7: Whole-branch verification (no release)

- [ ] **Step 1:** `npx vitest run`, `npm run typecheck`, `npm run lint`, `npm run build`, `bash tests/database/run-migrations.sh`, `git diff --check main...HEAD`. All must pass; lint 0 errors (the known `GameLive` `_props` warning is allowed).
- [ ] **Step 2: Look at it.** Run a local production build against a throwaway stand-in database (as done for 0016 and 0017; never hosted) with made-up players covering: a player with 5 badges, one with none, one with a stale saved slot. Screenshot at 390 px and 1280 px: Total score, Pts per game, Notable wins (no badges), an 8 Fei board (no badges), Settings (automatic, then a custom order), and the result screen with the card and with the pop-up. Look at every screenshot. Check the badge line fits at 390 px with no sideways scroll.
- [ ] **Step 3:** `/code-review high main..HEAD`, fix real findings, re-run Step 1.
- [ ] **Step 4: STOP.** Report to Bryan. Release is two gates he gives separately: (1) PING HIM TO SWITCH TO THE HOTSPOT, then dry run `npx supabase db push --linked --dry-run` naming only `0022_achievement_badges.sql`, apply, verify on hosted (ledger row, five functions service-role only, table with no browser grants, `displayed_badges` on a real page of players read as `service_role`); (2) push `main`, then verify live by a positive marker (a badge image under `/badges/` on the public board).
