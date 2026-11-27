\set ON_ERROR_STOP on

-- Behavioural proofs for migration 0023 (rare and uncommon hand badges, automatic order B).
-- Runs right after badge_cases.sql in the same database and reuses its badge_test helpers.
-- Role denial probes live in run-migrations.sh. Ids start 40000000- like 0022's, with players 21-28,
-- tables a6/a7 and claims ffff-...1nn, so nothing here touches a 0022 fixture.
create function badge_test.key(p_name text) returns text language sql stable as
$$ select rarity || '_' || id from notable_hands where name = p_name $$;

insert into auth.users (id, email, raw_user_meta_data)
select badge_test.p(i), 'badge' || i || '@example.com', jsonb_build_object('full_name', 'Badge ' || i)
from generate_series(21, 28) i;
insert into tables (id, code, label) values
  ('40000000-0000-0000-0000-0000000000a6', 'BADGE46', 'Badge table 6'),
  ('40000000-0000-0000-0000-0000000000a7', 'BADGE47', 'Badge table 7');

-- 21: one win tagged Pure Suit (rare).
select badge_test.play(21, 1, badge_test.at(1), 0);
select badge_test.claim(101, 21, 1, array['Pure Suit']);
-- 22: one win tagged All Pungs (uncommon).
select badge_test.play(22, 1, badge_test.at(1), 0);
select badge_test.claim(102, 22, 1, array['All Pungs']);
-- 23: one win tagged {Nine Gates, Pure Suit, All Pungs}: legendary, rare and uncommon at once.
select badge_test.play(23, 1, badge_test.at(1), 0);
select badge_test.claim(103, 23, 1, array['Nine Gates', 'Pure Suit', 'All Pungs']);
-- 24: the same rare + uncommon win on an ended 8 Fei game and on an active Regular game.
select badge_test.play(24, 1, badge_test.at(1), 0, 'fei');
select badge_test.play(24, 2, badge_test.at(2), 0, 'regular', 'active', '40000000-0000-0000-0000-0000000000a6');
select badge_test.claim(104, 24, 1, array['Pure Suit', 'All Pungs']);
select badge_test.claim(105, 24, 2, array['Pure Suit', 'All Pungs']);
-- 25: one win tagged {Pure Suit, Ping Hu}; it is retagged and deleted below.
select badge_test.play(25, 1, badge_test.at(1), 0);
select badge_test.claim(106, 25, 1, array['Pure Suit', 'Ping Hu']);
-- 26: order B. +1,000 in game 1, 99 games at 0 (100 games); Nine Gates, Pure Suit, All Pungs and
-- Ping Hu won in games 2-5. Also earns winnings_500 and games_50, which automatic slots never show.
select badge_test.play(26, 1, badge_test.at(1), 1000);
select badge_test.play(26, m, badge_test.at(m), 0) from generate_series(2, 100) m;
select badge_test.claim(107, 26, 2, array['Ping Hu']);
select badge_test.claim(108, 26, 3, array['All Pungs']);
select badge_test.claim(109, 26, 4, array['Pure Suit']);
select badge_test.claim(110, 26, 5, array['Nine Gates']);
-- 27: only uncommon badges: six uncommon hands, one per game, logged in reverse name order.
create table badge_test.six_uncommon as
select name, row_number() over (order by name, id) i from notable_hands where rarity = 'uncommon' order by name, id limit 6;
select badge_test.play(27, i::int, badge_test.at(i::int), 0) from badge_test.six_uncommon;
select badge_test.claim(120 + i::int, 27, 7 - i::int, array[name]) from badge_test.six_uncommon;
-- 28: rare and uncommon only, no ladder: Zi Mo, Pure Suit, Kong on Kong in that logging order.
select badge_test.play(28, 1, badge_test.at(1), 0);
select badge_test.claim(130, 28, 1, array['Zi Mo', 'Pure Suit', 'Kong on Kong']);

-- ---------------------------------------------------------------------------
-- Earning
-- ---------------------------------------------------------------------------
select badge_test.assert_true(badge_test.key('Pure Suit') like 'rare\_%' and badge_test.key('All Pungs') like 'uncommon\_%',
  'fixture check: Pure Suit is rare and All Pungs is uncommon in the catalogue');
select badge_test.assert_true(
  (select array_agg(badge_key || '|' || hand_name || '|' || earned_game_id) from player_badges(array[badge_test.p(21)]))
    = array['rare_' || badge_test.hand('Pure Suit') || '|Pure Suit|' || badge_test.g(21, 1)],
  'a rare-tagged win earns rare_<id> with its hand name and earning game');
select badge_test.assert_true(
  (select array_agg(badge_key || '|' || hand_name || '|' || earned_game_id) from player_badges(array[badge_test.p(22)]))
    = array['uncommon_' || badge_test.hand('All Pungs') || '|All Pungs|' || badge_test.g(22, 1)],
  'an uncommon-tagged win earns uncommon_<id> with its hand name and earning game');
select badge_test.assert_true(
  badge_test.keys(23) = (select array_agg(k order by k) from unnest(array[
    'legendary_' || badge_test.hand('Nine Gates'), 'rare_' || badge_test.hand('Pure Suit'),
    'uncommon_' || badge_test.hand('All Pungs')]) k)
  and (select bool_and(earned_game_id = badge_test.g(23, 1)) from player_badges(array[badge_test.p(23)])),
  'a {legendary, rare, uncommon} win earns all three badges at that game');
select badge_test.assert_true(badge_test.keys(24) = '{}',
  'rare and uncommon wins on an 8 Fei game or an active game earn nothing');
select badge_test.assert_true(
  (select count(*) = 0 from player_badges(array[badge_test.p(21), badge_test.p(22), badge_test.p(23),
     badge_test.p(25), badge_test.p(26), badge_test.p(27), badge_test.p(28)])
   where badge_key not like 'games\_%' and badge_key not like 'winnings\_%'
     and (hand_name is null or hand_name <> (select name from notable_hands
                                             where id = substr(badge_key, strpos(badge_key, '_') + 1)::uuid))),
  'every hand badge carries the name of the hand its key names');

-- ---------------------------------------------------------------------------
-- Match result
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  (select array_agg(badge_key || '|' || hand_name order by badge_key) from match_badges(badge_test.g(23, 1)))
    = (select array_agg(k order by k) from unnest(array[
        'legendary_' || badge_test.hand('Nine Gates') || '|Nine Gates',
        'rare_' || badge_test.hand('Pure Suit') || '|Pure Suit',
        'uncommon_' || badge_test.hand('All Pungs') || '|All Pungs']) k),
  'match_badges returns the rare and uncommon badges a game earned, with hand names');
select badge_test.assert_true(
  (select array_agg(badge_key order by badge_key) from match_badges(badge_test.g(26, 4)))
    = array['rare_' || badge_test.hand('Pure Suit')],
  'match_badges of a later game returns only what that game earned');
select badge_test.assert_true(
  (select count(*) = 0 from match_badges(badge_test.g(24, 1))) and (select count(*) = 0 from match_badges(badge_test.g(24, 2))),
  'match_badges of an 8 Fei or an active game holding rare/uncommon wins is empty');

-- ---------------------------------------------------------------------------
-- Undo
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  badge_test.keys(25) = (select array_agg(k order by k) from unnest(array[
    'rare_' || badge_test.hand('Pure Suit'), 'uncommon_' || badge_test.hand('Ping Hu')]) k),
  'before undo, the {Pure Suit, Ping Hu} win earns a rare and an uncommon badge');
select update_notable_win_hands(badge_test.claim_id(106), badge_test.p(25), array[badge_test.hand('Ping Hu')]);
select badge_test.assert_true(badge_test.keys(25) = array['uncommon_' || badge_test.hand('Ping Hu')],
  'retagging the win to Ping Hu only removes the rare badge');
select update_notable_win_hands(badge_test.claim_id(106), badge_test.p(25), array[badge_test.hand('Pure Suit')]);
select badge_test.assert_true(badge_test.keys(25) = array['rare_' || badge_test.hand('Pure Suit')],
  'retagging it to Pure Suit only removes the uncommon badge and brings the rare one back');
select delete_notable_win(badge_test.claim_id(106), badge_test.p(25));
select badge_test.assert_true(badge_test.keys(25) = '{}', 'deleting the win removes the rare badge');

-- ---------------------------------------------------------------------------
-- Automatic slots, order B
-- ---------------------------------------------------------------------------
select badge_test.assert_true(
  badge_test.keys(26) @> array['winnings_500', 'winnings_1000', 'games_50', 'games_100',
                               'uncommon_' || badge_test.hand('Ping Hu')],
  'fixture check: 26 has earned the lower ladder steps and Ping Hu too');
select badge_test.assert_true(
  badge_test.shown(26) = array['1:legendary_' || badge_test.hand('Nine Gates'), '2:winnings_1000', '3:games_100',
                               '4:rare_' || badge_test.hand('Pure Suit'), '5:uncommon_' || badge_test.hand('All Pungs')],
  'order B: legendary, top winnings, top games, rare, uncommon (All Pungs before Ping Hu by name); max five');
select badge_test.assert_true(
  (select array_agg(coalesce(hand_name, '-') order by slot) = array['Nine Gates', '-', '-', 'Pure Suit', 'All Pungs']
   from displayed_badges(array[badge_test.p(26)])),
  'displayed hand badges carry their hand name, ladder badges none');
select badge_test.assert_true(
  badge_test.shown(27) = (select array_agg(i || ':uncommon_' || h.id order by i)
                          from badge_test.six_uncommon s join notable_hands h using (name) where i <= 5),
  'a player with only uncommon badges shows the first five by hand name, whatever order they were won in');
select badge_test.assert_true(
  badge_test.shown(28) = array['1:rare_' || badge_test.hand('Kong on Kong'), '2:rare_' || badge_test.hand('Pure Suit'),
                               '3:uncommon_' || badge_test.hand('Zi Mo')],
  'rare by hand name, then uncommon, when there is no ladder badge');

-- ---------------------------------------------------------------------------
-- Saved slots
-- ---------------------------------------------------------------------------
select set_badge_slots(badge_test.p(21), array[null, 'rare_' || badge_test.hand('Pure Suit'), null, null, null]);
select badge_test.assert_true(
  badge_test.shown(21) = array['2:rare_' || badge_test.hand('Pure Suit')]
  and (select hand_name = 'Pure Suit' from displayed_badges(array[badge_test.p(21)])),
  'set_badge_slots accepts an earned rare key, and it shows with its hand name');
select badge_test.assert_true(
  badge_test.refusal(format($q$select set_badge_slots(%L, array[%L, null, null, null, null])$q$,
    badge_test.p(21), 'uncommon_' || badge_test.hand('All Pungs'))) = 'badge not earned',
  'an uncommon key the player has not earned is refused');
select set_badge_slots(badge_test.p(22), array['uncommon_' || badge_test.hand('All Pungs'), null, null, null, null]);
select badge_test.assert_true(badge_test.shown(22) = array['1:uncommon_' || badge_test.hand('All Pungs')],
  'set_badge_slots accepts an earned uncommon key');
