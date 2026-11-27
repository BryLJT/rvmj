# Achievement badges: design

Date: 2026-11-26. Status: APPROVED by Bryan 2026-11-26 ("okay go build").
Clickable mockup of every screen below (private to Bryan): https://claude.ai/artifact/9DyHSSb99erxV6DXHXT3Lj ("RVMJ Badge Choices").

## 1. Intent

Players earn small animated 8-bit badges for milestones and show up to five of them under their name on the
leaderboard. Bryan's three badge families are rare hands, games played and total winnings. The point is a visible,
fun record of what each player has done at the table, on top of the existing scores.

## 2. Goals, non-goals, anti-goals

Goals
- 18 badges in three families (section 3), earned automatically from what RVMJ already records.
- Up to 5 badges on a player's leaderboard row, on their own line under the games count.
- Players choose which badges show, and in what order, in Settings; until they do, the app picks.
- New badges are announced on the match result screen.
- Every badge is 8-bit pixel art, designed around its own condition, and animated everywhere it appears.

Non-goals (decided)
- No badges for uncommon or rare hands.
- No badges from 8 Fei games, of any kind, including a legendary hand won in an 8 Fei game.
- Badges do not appear on the Notable wins board.
- No pop-up for badges a player already had before launch, or for wins added after the match from game history.

Anti-goals
- A badge must never contradict the game record. A badge whose cause is undone must disappear (section 4.3).
- The badge line must never make the leaderboard unusable on a phone.
- Badge art must not be tied to the data model: changing a badge's look must not touch how badges are earned or stored.

## 3. The badges

| Family | Badges | Earned when |
|---|---|---|
| Games played | 50, 100, 150, 200 games | The player's count of ended Regular games reaches the step. |
| Total winnings | +500, +1,000, +1,500, +2,000 points | The player's running Total score (points, Regular games, in the order games ended) reaches the step at any point. |
| Legendary hands | One badge per legendary hand (10 today) | The player is the winner on a logged notable win, in an ended Regular game, that carries that hand as one of its labels. |

Legendary hands today (from `notable_hands`, `rarity = 'legendary'`): Thirteen Wonders, Heavenly Hand, Earthly Hand,
Great Winds, Four Concealed Pungs, All Honors, All Green, Nine Gates, Big Three Dragons, Small Four Winds. The legendary
family follows the catalogue: a hand promoted to legendary later gets a badge with no code change (see 7.2 for art).

"Total winnings" means the Total score number on the board, in points. A game counts once it is ended (`games.status =
'ended'`). "Regular" means `games.variant = 'regular'`.

## 4. Rules (all decided by Bryan unless marked as Alfred's call)

### 4.1 Keep once reached
A badge stays once reached, even if the player's total later drops below the step. For winnings this means the badge
tests the player's HIGHEST running total ever, not today's total.

### 4.2 Approach: worked out from the records (Bryan chose approach A)
Badges are NOT stored. Each time a page needs them, the database works them out from the game history:
- games played: count of ended Regular games the player sat in;
- winnings: the maximum of the running sum of `game_players.final_total` over the player's ended Regular games,
  ordered by `games.ended_at` (ties broken by game id);
- legendary: existence of a claim in `notable_claims` won by the player, joined through `notable_claim_types` to a
  `notable_hands` row with `rarity = 'legendary'`, in an ended Regular game.

The only new stored data is each player's chosen slots (section 5.2).

Approaches considered:
- A. Work badges out from the records (chosen). Keep-once-reached, undo, and badges for past play all follow from the
  history with no extra code. Cost: a computation on read, small at today's scale (about 460 games).
- B. Save each badge when it is earned. Fastest to read, but needs extra code in "Delete this win" and in reopen to
  remove badges, plus a one-off backfill; badges can drift from the records. Rejected.
- C. Work out and also keep a saved copy refreshed after each match. Two copies to keep in step. Rejected for now;
  it is the upgrade path if reads ever become slow.

### 4.3 Undo removes the badge
If the cause of a badge is undone, the badge goes away: a deleted win (`delete_notable_win`, 0021), a changed win
(`update_notable_win_hands`, 0021) that no longer carries the legendary hand, or a reopened match (`reopen_game`) whose
corrected result no longer reaches a step, or that is no longer Regular. Under approach A this needs no special code:
the records change, so the next read changes. A badge sitting in a player's chosen slot that stops being earned simply
stops showing; the slot then reads as empty (Alfred's call).

### 4.4 Badges for past play (Alfred's call, stated to Bryan, not objected to)
On launch, every player has the badges their history already earns. No pop-up is shown for these.

### 4.5 Filters (Alfred's call)
A badge is a fact about the player. It does not change when the board is narrowed by academic year or by house.

## 5. Screens

### 5.1 Leaderboard rows
- Shown on the Total score and Pts per game tabs of the Regular game view only. Not on Notable wins, and NOT on any
  8 Fei board (Bryan, 2026-11-26: a player's Regular badges do not show on the 8 Fei boards).
- The badges sit on their OWN LINE under the games count (`BoardRow`: name / house / context / badges). No legend
  anywhere on the board.
- At most 5 badges, each 32 px, in the order of the player's slots (5.2). A player with no badges gets no badge line,
  so their row keeps today's height.

### 5.2 Choosing badges in Settings (`/account`)
- A "Your badges" section shows a live preview of the player's row, then five slot outlines, then their earned badges,
  then the badges not yet earned (faded, with progress such as "36 more games" or "Best so far +1,267"; legendary
  ones read "Not won yet").
- Interaction: tap a slot, then an earned badge, to put the badge in that slot; or tap a badge, then a slot. Putting a
  badge into a filled slot swaps the two (Alfred's call). A filled slot offers "Empty this slot" (Alfred's call).
  "Go back to automatic" clears the player's choice (Alfred's call). Only earned badges can be placed.
- Automatic (no saved choice): the app fills the slots in this order: every legendary badge the player has, then
  the HIGHEST winnings step only, then the HIGHEST games step only. Lower steps never fill a slot automatically, and
  slots left over stay empty (Bryan, 2026-11-26, rule A; the order is Alfred's, accepted with "okay to the auto
  assign"). Example: +500, +1,000, +1,500 and 50, 100 games with no legendary badge gives "+1,500 · 100 games".
  A player with more than 5 legendary badges shows the first 5 and no ladder badge. Order inside the legendary family:
  by hand name, then id (Alfred's call; `notable_hands` stores no order of its own). Note: the Settings mockup's
  automatic fill predates this rule and shows a lower step; the rule here wins.
- Once a player saves any arrangement, it overrides automatic. An empty slot in a saved arrangement STAYS EMPTY:
  a newly earned badge waits until the player places it.
- Stored as one row per player holding five slot values (each a badge key or empty), written only through a
  server-side function that checks the caller is that player and that every placed badge is earned at write time.
  No browser role writes it directly, matching the project's existing access pattern.

### 5.3 The match result screen
Today's ended-match view (`ChipLive.tsx` when ended: "Final result", the game label, the four seat rows, "Game
locked") gains two things, on EVERY phone, in one shared layout:
1. In the score list, each player who earned badges in this match shows them small (32 px) beside their name.
2. Below the score list, a "New badges at this table" card groups this match's new badges by player, at 64 px with
   their names. The card is absent when nobody earned anything.

A player who earned at least one badge in this match first sees a pop-up over the result screen: one badge at a time,
large (128 px), with "Next badge" and finally "Nice", plus a link to choose where it shows. After "Nice" they see the
same result screen as everyone else. A player who earned nothing goes straight to the result screen.

"Earned in this match" is worked out from history (approach A): a games step whose count is reached exactly at this
game; a winnings step whose running total first reaches it at this game; a legendary badge whose first qualifying
win is in this game. A legendary win logged during the match is therefore announced on that match's result screen.

When the pop-up shows (Alfred's call, to be confirmed by the builder against how the screen updates today): only on a
phone that saw this match end while open, so revisiting an old match later does not replay it. The card and the
small badges remain part of the result screen and may show on a revisit, since they describe that match truthfully.

## 6. Constraints

- Database first. The badge functions and the slots table ship as a new migration (next free number after `0021`),
  applied to hosted Supabase and verified there BEFORE the app that reads them is pushed. Two separate approvals from
  Bryan, as for every earlier RVMJ release.
- Existing migrations are history and are never edited.
- All badge reads happen on the server, as the rest of the boards do. Badges are public on the public boards.
- Animation must stay cheap: up to 50 rows times 5 badges are animated on one board page. CSS sprite stepping on a
  background image, no script per badge. Players who ask their phone for reduced motion see the first frame only
  (Alfred's call).
- Phone first. The badge line must fit a 390 px wide phone with no sideways scroll.

## 7. Art

### 7.1 Style and format (decided)
- 8-bit pixel art, 32 by 32 pixels, shown at whole multiples only (32, 64, 128 px) with pixelated scaling.
- Each badge is designed around its condition. Every badge is animated, everywhere it appears.
- Each badge is a horizontal strip of frames; each badge carries its own frame count and loop length
  (games played, the calendar ladder: 16 frames over 2 s; total winnings, the treasure ladder: 8 frames over 1 s;
  Thirteen Wonders: 16 frames over 2 s). The art and timing for all badges live in ONE catalogue the rest of the app reads by badge key, so the
  look can change without touching anything else (Bryan: "I want to decide and change later").

### 7.2 Approved designs
- Games played: the calendar ladder. A page turns from the game before to the new step (49 to 50, 99 to 100,
  149 to 150, 199 to 200), the new number drawn large, then it flashes.
- Total winnings: the treasure ladder. +500 a big shaded coin with two small stacks; +1,000 a pile of gold bars;
  +1,500 a bag of gold that drops a coin; +2,000 a jewelled crown with a large centred 2K and the gems on its band.
  Labels on the first three stay small until Bryan has seen them on a real phone.
- Thirteen Wonders: design C. The 十三幺 banner above a 13-tile rack; a shine sweeps the rack and each character
  lights as the shine passes under it; then glitter flashes in both corners of the gap.
- The other 9 legendary hands: NOT YET DESIGNED. They follow the Thirteen Wonders grammar (the hand's name and its
  tiles, light moving in order). Bryan picks each design before release; this blocks release, not building.
- A legendary hand with no art yet (for example one promoted later) shows a generic legendary badge, never nothing.

### 7.3 Source
The drawing scripts that produced the approved art, and the finished picture strips, go into the repo together, so
any badge can be redrawn by changing its script. The durable copy is the Orca working copy
`/Users/bryan/orca/workspaces/RVMJ/badge-art` (branch `BryLJT/badge-art`, local only), folder `badge-art/`:
- `tools/sprites.py`, `tools/sprites2.py`, `tools/sprites3.py`: the scripts (verified to redraw `approved/` byte for byte).
- `approved/calendar.png`: games played, 4 rows (50, 100, 150, 200), 16 frames, drawn by `sprites2.calendar`.
- `approved/treasure.png`: total winnings, 4 rows (+500, +1,000, +1,500, +2,000), 8 frames, drawn by
  `sprites2.t500`, `t1k`, `t15k`, `t2k`.
- `approved/thirteen3.png`: an options sheet of 10 rows; ONLY row index 6 (zero-based) is approved, Thirteen Wonders
  design C, 16 frames, drawn by `sprites3.c_name_rack`. The other rows are rejected options.
- The 9 other legendary hands are being designed in that working copy; their choices land in `badge-art/DECISIONS.md`
  and `badge-art/approved/legendary.png`.
Ignore older sheets in any session scratchpad (`thirteen.png`, `thirteen2.png`, `games100.png`, `points1k.png`):
they are superseded drafts.

## 8. Left to the builder
- The exact SQL shape: one function returning badges for a list of players, a view, or both; and how "earned in this
  match" is computed. It must read as the server reads every other board (service role), with no browser grants.
- Badge keys (stable identifiers, for example `games_50`, `winnings_1000`, and a legendary key tied to the hand's
  catalogue id rather than its display name).
- The pop-up trigger mechanics within the rule in 5.3.
- Component structure, file locations, tests (the project's real-PostgreSQL harness must cover the badge rules,
  including keep-once-reached, undo, 8 Fei exclusion and the automatic order).

## 9. Out of scope, recorded elsewhere
Faster home-screen opening (KIV) and a "Join match" button for players without NFC are separate requests from the
same day; see the project notes.

## 10. Follow-up (approved by Bryan 2026-11-27): rare and uncommon hand badges

This section REVERSES the non-goal "No badges for uncommon or rare hands" (Bryan asked the badge-art session for
badges for every hand type; approved here as option A: shipped after the legendary release).

- **13 new badges**, one per rare and uncommon hand in `notable_hands` today. Rare: Small Three Dragons, Pure Suit,
  Kong on Kong, Robbing the Kong, Last Tile Catch, Last Discard Catch. Uncommon: All Pungs, Mixed Suit, Men Qing,
  Hua Shang, All Simples, Ping Hu, Zi Mo. Earned exactly like legendary (section 3/4): the player is the winner of a
  logged win in an ended Regular game whose labels include that hand; undo removes it; 8 Fei never earns.
- **Keys:** `rare_<notable_hands.id>`, `uncommon_<notable_hands.id>` (Alfred's call). A hand whose rarity changes
  later gets a new key; a saved slot holding the old key then reads empty (stale-key rule, section 5.2).
- **Automatic slots, order B (Bryan):** every legendary badge, then the top winnings step, then the top games step,
  then rare badges, then uncommon badges; at most 5; inside the legendary, rare and uncommon groups by hand name,
  then id. Supersedes the automatic rule in 5.2 (which had no rare/uncommon).
- **Everywhere else unchanged:** board line, Settings (the new badges appear in Earned / Not earned yet, "Not won
  yet" when not won), result screen card and pop-up ("You won <hand>.").
- **Badges stay all-time** (Bryan, 2026-11-27): no academic-year reset; year pills only narrow the boards.
- **Art:** Bryan's picks, rendered unchanged from the badge-art sheets `approved/rare.png` (6 rows) and
  `approved/uncommon.png` (7 rows); row order and drawing functions in the badge-art `DECISIONS.md`
  ("SHEETS FOR THE OTHER HANDS"). Art is keyed by hand NAME, like legendary.
- **Database:** a new migration `0023` replaces the badge functions (0022 is applied on hosted and immutable).
  Nobody had saved a slot arrangement when 0022 went live, so no data needs moving.
