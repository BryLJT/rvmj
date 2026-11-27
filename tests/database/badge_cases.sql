\set ON_ERROR_STOP on

-- Behavioural proofs for migration 0022 (achievement badges, worked out from game history).
-- Role denial probes live in run-migrations.sh, as for 0021.
-- Every id here starts 40000000-, and every assertion reads only these players.
create schema badge_test;
create function badge_test.assert_true(condition boolean, message text) returns void
language plpgsql as $$ begin if condition is not true then raise exception 'badge assertion: %', message; end if; end $$;
create function badge_test.refusal(sql text) returns text
language plpgsql as $$ begin execute sql; return '(no error)'; exception when others then return sqlerrm; end $$;

-- Player n is 40000000-0000-0000-0000-0000000000nn; game m of player n is 40000000-0000-0000-00nn-0000000000mm.
create function badge_test.p(n int) returns uuid language sql immutable as
$$ select ('40000000-0000-0000-0000-' || lpad(n::text, 12, '0'))::uuid $$;
create function badge_test.g(n int, m int) returns uuid language sql immutable as
$$ select ('40000000-0000-0000-' || lpad(n::text, 4, '0') || '-' || lpad(m::text, 12, '0'))::uuid $$;
create function badge_test.at(h int) returns timestamptz language sql immutable as
$$ select '2060-01-01T00:00:00Z'::timestamptz + make_interval(hours => h) $$;
create function badge_test.hand(p_name text) returns uuid language sql stable as
$$ select id from notable_hands where name = p_name $$;
create function badge_test.legendary(p_name text) returns text language sql stable as
$$ select 'legendary_' || id from notable_hands where name = p_name $$;
-- One single-seat game: the badge rules read one player's rows, so a table of one is enough.
create function badge_test.play(n int, m int, ended timestamptz, total int,
  variant text default 'regular', status text default 'ended',
  tbl uuid default '40000000-0000-0000-0000-0000000000a1') returns void
language sql as $$
  insert into games (id, table_id, status, mode, variant, started_at, ended_at)
  values (badge_test.g(n, m), tbl, status, 'chips', variant, ended - interval '1 hour', ended);
  insert into game_players (game_id, player_id, seat, final_total) values (badge_test.g(n, m), badge_test.p(n), 'E', total);
$$;
create function badge_test.claim(c int, n int, m int, hands text[]) returns void
language sql as $$
  insert into notable_claims (id, game_id, player_id, notable_hand_id, logged_by)
  values (('40000000-0000-0000-ffff-' || lpad(c::text, 12, '0'))::uuid, badge_test.g(n, m), badge_test.p(n),
          badge_test.hand(hands[1]), badge_test.p(n));
  -- The insert trigger (0011) stored the first label; the rest are extra labels.
  insert into notable_claim_types (claim_id, notable_hand_id)
  select ('40000000-0000-0000-ffff-' || lpad(c::text, 12, '0'))::uuid, badge_test.hand(h)
  from unnest(hands[2:]) h;
$$;
create function badge_test.claim_id(c int) returns uuid language sql immutable as
$$ select ('40000000-0000-0000-ffff-' || lpad(c::text, 12, '0'))::uuid $$;
-- What a player has earned, as sorted 'key' strings, and where one badge was earned.
create function badge_test.keys(n int) returns text[] language sql as
$$ select coalesce(array_agg(badge_key order by badge_key), '{}') from player_badges(array[badge_test.p(n)]) $$;
create function badge_test.earned(n int, k text) returns uuid language sql as
$$ select earned_game_id from player_badges(array[badge_test.p(n)]) where badge_key = k $$;
create function badge_test.shown(n int) returns text[] language sql as
$$ select coalesce(array_agg(slot || ':' || badge_key order by slot), '{}') from displayed_badges(array[badge_test.p(n)]) $$;

insert into auth.users (id, email, raw_user_meta_data)
select badge_test.p(i), 'badge' || i || '@example.com', jsonb_build_object('full_name', 'Badge ' || i)
from generate_series(1, 12) i;
-- a1 holds only ended (and expired) games. Every game that is or becomes active gets a table of its own.
insert into tables (id, code, label)
select ('40000000-0000-0000-0000-0000000000a' || i)::uuid, 'BADGE4' || i, 'Badge table ' || i
from generate_series(1, 5) i;

-- A (1): +300, +220 (running +520), -420 (running +100). Then an 8 Fei +2000 and an expired +2000.
select badge_test.play(1, 1, badge_test.at(1), 300);
select badge_test.play(1, 2, badge_test.at(2), 220);
select badge_test.play(1, 3, badge_test.at(3), -420);
select badge_test.play(1, 4, badge_test.at(4), 2000, 'fei');
select badge_test.play(1, 5, badge_test.at(5), 2000, 'regular', 'expired');
-- B (2): +400, then +700 in one game (running +1,100).
select badge_test.play(2, 1, badge_test.at(1), 400);
select badge_test.play(2, 2, badge_test.at(2), 700);
-- C (3): exactly +500, exactly +1,000, then 48 games at 0 (50 games). Nine Gates logged before All Green.
select badge_test.play(3, 1, badge_test.at(1), 500);
select badge_test.play(3, 2, badge_test.at(2), 500);
select badge_test.play(3, m, badge_test.at(m), 0) from generate_series(3, 50) m;
select badge_test.claim(1, 3, 10, array['Nine Gates']);
select badge_test.claim(2, 3, 20, array['All Green']);
-- D (4): +500 on a table of its own (it is reopened later), then 50 games at 0 (51 games).
select badge_test.play(4, 1, badge_test.at(1), 500, 'regular', 'ended', '40000000-0000-0000-0000-0000000000a4');
select badge_test.play(4, m, badge_test.at(m), 0) from generate_series(2, 51) m;
-- E (5): two games that ended at the same moment. The higher id is inserted first and loses +600;
-- the lower id wins +600. By game id the running total is +600 then 0; the other way it never passes 0.
select badge_test.play(5, 2, badge_test.at(1), -600);
select badge_test.play(5, 1, badge_test.at(1), 600);
-- F (6): 50 games, ended in the reverse order of their ids. The 50th by end time is game 1.
select badge_test.play(6, m, badge_test.at(51 - m), 0) from generate_series(1, 50) m;
-- G (7): 49 games.
select badge_test.play(7, m, badge_test.at(m), 0) from generate_series(1, 49) m;
-- H (8): 60 ended games of which 15 are 8 Fei, plus 5 expired Regular games and 1 active one.
select badge_test.play(8, m, badge_test.at(m), 0) from generate_series(1, 45) m;
select badge_test.play(8, m, badge_test.at(m), 0, 'fei') from generate_series(46, 60) m;
select badge_test.play(8, m, badge_test.at(m), 0, 'regular', 'expired') from generate_series(61, 65) m;
select badge_test.play(8, 66, badge_test.at(66), 0, 'regular', 'active', '40000000-0000-0000-0000-0000000000a5');
-- L (9): one legendary claim each on an ended Regular game, an ended 8 Fei game and an active game.
select badge_test.play(9, 1, badge_test.at(1), 0);
select badge_test.play(9, 2, badge_test.at(2), 0, 'fei');
select badge_test.play(9, 3, badge_test.at(3), 0, 'regular', 'active', '40000000-0000-0000-0000-0000000000a2');
select badge_test.claim(3, 9, 1, array['Heavenly Hand', 'All Pungs']);
select badge_test.claim(4, 9, 2, array['Heavenly Hand', 'All Pungs']);
select badge_test.claim(5, 9, 3, array['Heavenly Hand', 'All Pungs']);
-- R (10): +600 with All Honors, +600, then 0 with All Honors again. Game 1 is reopened later.
select badge_test.play(10, 1, badge_test.at(1), 600, 'regular', 'ended', '40000000-0000-0000-0000-0000000000a3');
select badge_test.play(10, 2, badge_test.at(2), 600);
select badge_test.play(10, 3, badge_test.at(3), 0);
select badge_test.claim(6, 10, 1, array['All Honors']);
select badge_test.claim(7, 10, 3, array['All Honors']);
-- N (11): one game at 0. Earns nothing.
select badge_test.play(11, 1, badge_test.at(1), 0);
-- S (12): the first six legendary hands by name, one per game, then +500.
create table badge_test.six as
select name, row_number() over (order by name, id) i from notable_hands where rarity = 'legendary' order by name, id limit 6;
select badge_test.play(12, i::int, badge_test.at(i::int), 0) from badge_test.six;
select badge_test.claim(10 + i::int, 12, i::int, array[name]) from badge_test.six;
select badge_test.play(12, 7, badge_test.at(7), 500);

-- ---------------------------------------------------------------------------
-- Games played
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  badge_test.keys(6) = array['games_50'] and badge_test.earned(6, 'games_50') = badge_test.g(6, 1),
  'games_50 is earned at exactly the 50th ended Regular game by end time');
select badge_test.assert_true(
  (select earned_at = badge_test.at(50) from player_badges(array[badge_test.p(6)])),
  'earned_at is the end time of the earning game');
select badge_test.assert_true(badge_test.keys(7) = '{}', '49 games earn nothing');
select badge_test.assert_true(badge_test.keys(8) = '{}',
  '60 ended games of which 15 are 8 Fei, plus expired and active Regular games, earn no games_50');

-- ---------------------------------------------------------------------------
-- Total winnings
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  badge_test.keys(1) = array['winnings_500'] and badge_test.earned(1, 'winnings_500') = badge_test.g(1, 2),
  'keep once reached: A reached +520 then dropped to +100 and keeps winnings_500 only (8 Fei and expired +2000 ignored)');
select badge_test.assert_true(
  badge_test.earned(3, 'winnings_500') = badge_test.g(3, 1) and badge_test.earned(3, 'winnings_1000') = badge_test.g(3, 2),
  'a winnings step is reached at exactly the step (+500, then +1,000)');
select badge_test.assert_true(
  badge_test.keys(2) = array['winnings_1000', 'winnings_500']
  and badge_test.earned(2, 'winnings_500') = badge_test.g(2, 2)
  and badge_test.earned(2, 'winnings_1000') = badge_test.g(2, 2),
  'two steps in one game: +400 to +1,100 earns winnings_500 and winnings_1000 at that game');
select badge_test.assert_true(
  (select array_agg(badge_key order by badge_key) = array['winnings_1000', 'winnings_500'] and bool_and(hand_name is null)
   from match_badges(badge_test.g(2, 2)) where player_id = badge_test.p(2)),
  'match_badges of that game returns both steps for B, with no hand name');
select badge_test.assert_true(
  (select count(*) = 0 from match_badges(badge_test.g(2, 1))),
  'match_badges of a game that earned nothing is empty');
select badge_test.assert_true(
  badge_test.keys(5) = array['winnings_500'] and badge_test.earned(5, 'winnings_500') = badge_test.g(5, 1),
  'ties on ended_at are ordered by game id for the running total');

-- ---------------------------------------------------------------------------
-- Legendary hands
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  (select array_agg(badge_key || '|' || hand_name || '|' || earned_game_id order by badge_key) from player_badges(array[badge_test.p(9)]))
    = array[badge_test.legendary('Heavenly Hand') || '|Heavenly Hand|' || badge_test.g(9, 1),
            'uncommon_' || badge_test.hand('All Pungs') || '|All Pungs|' || badge_test.g(9, 1)],
  -- Since 0023 (spec section 10) the uncommon label earns its own badge too.
  'a {legendary, uncommon} claim on an ended Regular game earns legendary_<id> named after the legendary hand (and, since 0023, uncommon_<id>); the fei and active claims earn nothing');
select badge_test.assert_true(
  (select count(*) = 0 from match_badges(badge_test.g(9, 2))) and (select count(*) = 0 from match_badges(badge_test.g(9, 3))),
  'match_badges of an 8 Fei game or an active game is empty');

-- ---------------------------------------------------------------------------
-- Undo
-- ---------------------------------------------------------------------------
select update_notable_win_hands(badge_test.claim_id(3), badge_test.p(9), array[badge_test.hand('All Pungs')]);
select badge_test.assert_true(badge_test.keys(9) = array['uncommon_' || badge_test.hand('All Pungs')],
  'retagging the win to uncommon only removes the legendary badge (the uncommon one stays, since 0023)');
select update_notable_win_hands(badge_test.claim_id(3), badge_test.p(9),
  array[badge_test.hand('Heavenly Hand'), badge_test.hand('All Pungs')]);
select badge_test.assert_true(badge_test.keys(9) = array[badge_test.legendary('Heavenly Hand'), 'uncommon_' || badge_test.hand('All Pungs')],
  'retagging it back brings the badge back');
select delete_notable_win(badge_test.claim_id(3), badge_test.p(9));
select badge_test.assert_true(badge_test.keys(9) = '{}', 'deleting the win removes the legendary badge');

select badge_test.assert_true(
  badge_test.keys(10) = array[badge_test.legendary('All Honors'), 'winnings_1000', 'winnings_500']
  and badge_test.earned(10, badge_test.legendary('All Honors')) = badge_test.g(10, 1)
  and badge_test.earned(10, 'winnings_500') = badge_test.g(10, 1),
  'before reopen, R earned All Honors and winnings_500 at game 1');
update games set status = 'active' where id = badge_test.g(10, 1); -- what reopen_game does
select badge_test.assert_true(
  (select count(*) = 0 from player_badges(array[badge_test.p(10)]) where earned_game_id = badge_test.g(10, 1))
  and badge_test.keys(10) = array[badge_test.legendary('All Honors'), 'winnings_500']
  and badge_test.earned(10, 'winnings_500') = badge_test.g(10, 2)
  and badge_test.earned(10, badge_test.legendary('All Honors')) = badge_test.g(10, 3),
  'after reopen, every badge earned at that game is gone (winnings_1000) or moves to a later game');
select badge_test.assert_true((select count(*) = 0 from match_badges(badge_test.g(10, 1))),
  'a reopened game announces no badges');

-- ---------------------------------------------------------------------------
-- Automatic slots
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  badge_test.shown(3) = array['1:' || badge_test.legendary('All Green'), '2:' || badge_test.legendary('Nine Gates'),
                              '3:winnings_1000', '4:games_50'],
  'automatic: legendary by hand name, then the top winnings step only, then the top games step only; no slot 5');
select badge_test.assert_true(
  (select array_agg(hand_name order by slot) = array['All Green', 'Nine Gates', null, null]
   from displayed_badges(array[badge_test.p(3)])),
  'displayed legendary badges carry their hand name, ladder badges none');
select badge_test.assert_true(badge_test.shown(11) = '{}', 'a player with nothing gets no rows');
select badge_test.assert_true(
  badge_test.shown(12) = (select array_agg(i || ':legendary_' || h.id order by i)
                          from badge_test.six s join notable_hands h using (name) where i <= 5),
  'six legendary badges show the first five by name and no ladder badge');
select badge_test.assert_true(
  (select count(distinct player_id) = 2 and count(*) = 9
   from displayed_badges(array[badge_test.p(3), badge_test.p(11), badge_test.p(12)])),
  'one call reads several players');

-- ---------------------------------------------------------------------------
-- Saved slots
-- ---------------------------------------------------------------------------
select set_badge_slots(badge_test.p(4), array['winnings_500', null, 'games_50', null, null]);
select badge_test.assert_true(badge_test.shown(4) = array['1:winnings_500', '3:games_50'],
  'saved slots show in their positions and empty slots stay empty');
select badge_test.assert_true(
  (select array_agg(case b.player_id when badge_test.p(4) then 'D' else 'C' end || b.slot || ':' || b.badge_key
                    order by b.player_id, b.slot)
   from displayed_badges(array[badge_test.p(4), badge_test.p(3)]) b)
    = array['C1:' || badge_test.legendary('All Green'), 'C2:' || badge_test.legendary('Nine Gates'),
            'C3:winnings_1000', 'C4:games_50', 'D1:winnings_500', 'D3:games_50'],
  'one call returns a saved arrangement and an automatic fill side by side');

select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array['winnings_1000', null, null, null, null])$q$)
    = 'badge not earned',
  'a badge the player has not earned is refused');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array['games_50', null, 'games_50', null, null])$q$)
    = 'badge placed twice',
  'a badge placed twice is refused');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array[null, null, null, null]::text[])$q$)
    = 'five slots expected',
  'four slots are refused');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array[null, null, null, null, null, null]::text[])$q$)
    = 'five slots expected',
  'six slots are refused');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(99), array[null, null, null, null, null]::text[])$q$)
    = 'no such player',
  'a player that does not exist is refused');
select badge_test.assert_true(
  (select slots = array['winnings_500', null, 'games_50', null, null] from player_badge_slots where player_id = badge_test.p(4)),
  'refused writes left the saved slots alone');

update games set status = 'active' where id = badge_test.g(4, 1); -- D's +500 game is reopened
select badge_test.assert_true(badge_test.shown(4) = array['3:games_50'],
  'a saved badge that is no longer earned shows as an empty slot');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array['winnings_500', null, 'games_50', null, null])$q$)
    = '(no error)',
  'saving again with the stale key already in the saved row is not refused');
select badge_test.assert_true(
  (select slots = array[null, null, 'games_50', null, null] from player_badge_slots where player_id = badge_test.p(4)),
  'the stale key is cleared to empty on write');
select badge_test.assert_true(
  badge_test.refusal($q$select set_badge_slots(badge_test.p(4), array['winnings_500', null, null, null, null])$q$)
    = 'badge not earned',
  'once cleared, the stale key is refused like any unearned badge');

select set_badge_slots(badge_test.p(4), null);
select badge_test.assert_true(
  (select count(*) = 0 from player_badge_slots where player_id = badge_test.p(4))
  and badge_test.shown(4) = array['1:games_50'],
  'saving null removes the arrangement and the player is automatic again');

-- ---------------------------------------------------------------------------
-- Progress
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  (select (games_played, best_total) = (3, 520) from badge_progress(badge_test.p(1))),
  'badge_progress(A) is 3 games and a best running total of +520');
select badge_test.assert_true(
  (select (games_played, best_total) = (2, 600) from badge_progress(badge_test.p(5))),
  'badge_progress follows the tie order too');
select badge_test.assert_true(
  (select (games_played, best_total) = (45, 0) from badge_progress(badge_test.p(8))),
  'badge_progress counts only ended Regular games');
