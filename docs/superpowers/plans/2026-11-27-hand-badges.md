# Rare and Uncommon Hand Badges Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps use checkbox syntax.

**Goal:** Add the 13 rare and uncommon hand badges (spec section 10) to the live badge system.
**Architecture:** Migration `0023` replaces `player_badges` and `displayed_badges` (`create or replace`, same signatures); `match_badges`, `set_badge_slots`, `badge_progress` follow automatically. App: catalogue art keyed by hand name; labels, Settings catalogue and pop-up line widen from legendary to all hands.
**Spec:** `docs/superpowers/specs/2026-11-26-achievement-badges-design.md` section 10 (binding) plus sections 3-7.

## Global Constraints
- Keys: `legendary_<id>`, `rare_<id>`, `uncommon_<id>`, plus the existing ladder keys. Function signatures and return columns of 0022 unchanged (`hand_name` filled for every hand badge).
- Automatic order B: legendary (name, id) → top winnings → top games → rare (name, id) → uncommon (name, id); max 5; leftovers empty.
- Only ended Regular games count; undo removes; 8 Fei never earns.
- `0023` restates every security property (security definer, `search_path = public`, execute service_role/postgres only) and asserts them at its foot like 0021/0022. 0001-0022 untouched.
- Art: strips pixel-identical to the badge-art approved sheet rows; 16 frames / 2 s, restFrame 15; keyed by exact `notable_hands.name`.
- No downloads, no hosted database, no push in any task. Commits end with the session trailers.

## Task 1: Art for the 13 hands
Files: copy `kit.py`, `others_rare.py`, `others_uncommon.py`, `others_round2.py`, `others_round3.py`, `others_round4.py`, `others_round5.py`, `pinghu_skip.py` from `/Users/bryan/orca/workspaces/RVMJ/badge-art/badge-art/tools/` into `scripts/badges/` unchanged; extend `scripts/badges/render.py` with 13 strips named `rare-<slug>.png` / `uncommon-<slug>.png` using the functions listed in the badge-art DECISIONS.md "SHEETS FOR THE OTHER HANDS"; render into `public/badges/`; add all 13 to the name-keyed art map in `src/lib/badge-art.ts` (rename `LEGENDARY_ART` to `HAND_ART`, keep `GENERIC_LEGENDARY` as the fallback for any hand without art).
- [ ] Test (tests/badge-art.test.ts): every strip in the map exists and is frames × 32 wide; `HAND_ART` has exactly the 23 hand names (10 legendary + 13); `badgeArt('rare_x','Pure Suit').src === '/badges/rare-pure-suit.png'`.
- [ ] Verify each new strip is pixel-identical to its row in `approved/rare.png` / `approved/uncommon.png` (script, print IDENTICAL per hand). Look at a 4× contact sheet of all 13 yourself.
- [ ] Commit `feat(badges): art for the rare and uncommon hands`.

## Task 2: Migration 0023 and its proofs
Files: `supabase/migrations/0023_hand_badges.sql`; `tests/database/badge_cases.sql` (extend) or a new `tests/database/hand_badge_cases.sql`; `tests/database/run-migrations.sh` (apply 0023 after every 0022 line, 7 places; cases + role probes).
- [ ] Cases: a rare-tagged win earns `rare_<id>` with `hand_name`; an uncommon-tagged win earns `uncommon_<id>`; a claim with labels {legendary, rare, uncommon} earns all three; fei and active games earn nothing; delete/retag removes; automatic order B exactly (fixture with Nine Gates, Pure Suit, All Pungs, Ping Hu, winnings_1000, games_100 → slots: legendary_<Nine Gates>, winnings_1000, games_100, rare_<Pure Suit>, uncommon_<All Pungs>); a player with only uncommon badges shows them in name order up to 5; `set_badge_slots` accepts an earned rare key; `match_badges` returns rare/uncommon badges earned in that game. Existing 0022 cases must still pass unchanged.
- [ ] Break it once on purpose (e.g. put uncommon before rare), watch it fail, restore.
- [ ] Commit `feat(db): rare and uncommon hand badges (0023)`.

## Task 3: App widening
Files: `src/lib/badge-art.ts` (`badgeLabel`: `rare_`/`uncommon_` keys → hand name), `src/lib/actions/badges.ts` (`getMyBadges`: the hand catalogue lists legendary, rare and uncommon hands, in the order legendary, rare, uncommon, each by name), `src/app/account/BadgeSlots.tsx` (not-earned hands read "Not won yet"), `src/app/game/[id]/NewBadgePopup.tsx` (meaning line "You won <hand>." for any hand key), plus tests.
- [ ] Tests: labels for rare/uncommon keys; Settings lists 23 hand badges + 8 ladder badges; a rare earned badge is placeable; pop-up meaning for `uncommon_x` 'Zi Mo' = "You won Zi Mo.".
- [ ] Commit `feat(badges): rare and uncommon badges in Settings and the result screen`.

## Task 4: Verify, look, stop
- [ ] Full gates (vitest, typecheck, lint, build, DB harness, diff-check). Whole-branch review. Look at the new art at 32/64 px in a browser preview at 375 px. STOP for release (hotspot confirmed by Bryan 2026-11-27): dry run names only 0023 → apply → verify on hosted → push → verify live.
