begin;

-- ---------------------------------------------------------------------------
-- 0023: rare and uncommon hand badges (spec section 10).
--
-- 0022 gave one badge per LEGENDARY hand. This widens the hand family to every rarity in the
-- catalogue: the player is the winner of a logged win in an ended Regular game whose labels include
-- the hand. Keys are '<rarity>_<notable_hands.id>' (legendary_, rare_, uncommon_). A hand whose rarity
-- changes later gets a new key, and a saved slot holding the old key reads empty (stale-key rule).
-- 8 Fei never earns, and undo still removes a badge with no code of its own (approach A, as 0022).
--
-- Automatic slots, order B (Bryan): every legendary badge, then the top winnings step, then the top
-- games step, then rare badges, then uncommon badges; at most five. Inside each hand group: by hand
-- name, then id.
--
-- Only player_badges and displayed_badges change, with the same signatures and return columns.
-- badge_progress, match_badges and set_badge_slots read player_badges and name no rarity, so they
-- follow without being replaced. Every security property is restated, and all five functions are
-- asserted at the foot, like 0022.
-- ---------------------------------------------------------------------------

-- Every badge each player has earned, with the game that earned it. hand_name is null for ladder badges.
create or replace function public.player_badges(p_player_ids uuid[])
returns table(player_id uuid, badge_key text, hand_name text, earned_game_id uuid, earned_at timestamptz)
language sql stable security definer set search_path = public as $$
  with ladder as (
    select gp.player_id, g.id as game_id, g.ended_at,
           row_number() over w as n,
           sum(coalesce(gp.final_total, 0)) over w as running
    from game_players gp
    join games g on g.id = gp.game_id and g.status = 'ended' and g.variant = 'regular'
    where gp.player_id = any(p_player_ids)
    window w as (partition by gp.player_id order by g.ended_at, g.id
                 rows between unbounded preceding and current row)
  ),
  games_steps as (
    select l.player_id, 'games_' || s.step as badge_key, null::text as hand_name, l.game_id, l.ended_at
    from ladder l
    join (values (50), (100), (150), (200)) s(step) on l.n = s.step
  ),
  winnings_steps as (
    select distinct on (l.player_id, s.step)
           l.player_id, 'winnings_' || s.step as badge_key, null::text as hand_name, l.game_id, l.ended_at
    from ladder l
    join (values (500), (1000), (1500), (2000)) s(step) on l.running >= s.step
    order by l.player_id, s.step, l.ended_at, l.game_id
  ),
  hands as (
    select distinct on (c.player_id, h.id)
           c.player_id, h.rarity || '_' || h.id as badge_key, h.name as hand_name, g.id as game_id, g.ended_at
    from notable_claims c
    join games g on g.id = c.game_id and g.status = 'ended' and g.variant = 'regular'
    join notable_claim_types t on t.claim_id = c.id
    join notable_hands h on h.id = t.notable_hand_id and h.rarity in ('legendary', 'rare', 'uncommon')
    where c.player_id = any(p_player_ids)
    order by c.player_id, h.id, g.ended_at, g.id
  )
  select * from games_steps
  union all select * from winnings_steps
  union all select * from hands
$$;

-- What each row shows: the saved slots that are still earned, or the automatic fill. Only filled slots.
create or replace function public.displayed_badges(p_player_ids uuid[])
returns table(player_id uuid, slot int, badge_key text, hand_name text)
language sql stable security definer set search_path = public as $$
  with earned as (
    select * from player_badges(p_player_ids)
  ),
  candidates as (
    select e.player_id, e.badge_key, e.hand_name,
           case split_part(e.badge_key, '_', 1) when 'legendary' then 1 when 'rare' then 4 else 5 end as family,
           substr(e.badge_key, strpos(e.badge_key, '_') + 1)::uuid as hand_id
    from earned e
    where e.badge_key like 'legendary\_%' or e.badge_key like 'rare\_%' or e.badge_key like 'uncommon\_%'
    union all
    (select distinct on (e.player_id) e.player_id, e.badge_key, e.hand_name, 2, null::uuid
     from earned e where e.badge_key like 'winnings\_%'
     order by e.player_id, split_part(e.badge_key, '_', 2)::int desc)
    union all
    (select distinct on (e.player_id) e.player_id, e.badge_key, e.hand_name, 3, null::uuid
     from earned e where e.badge_key like 'games\_%'
     order by e.player_id, split_part(e.badge_key, '_', 2)::int desc)
  ),
  automatic as (
    select c.player_id, c.badge_key, c.hand_name,
           row_number() over (partition by c.player_id order by c.family, c.hand_name, c.hand_id)::int as slot
    from candidates c
    where not exists (select 1 from player_badge_slots s where s.player_id = c.player_id)
  )
  select a.player_id, a.slot, a.badge_key, a.hand_name
  from automatic a where a.slot <= 5
  union all
  select s.player_id, k.slot::int, k.badge_key, e.hand_name
  from player_badge_slots s
  cross join lateral unnest(s.slots) with ordinality k(badge_key, slot)
  join earned e on e.player_id = s.player_id and e.badge_key = k.badge_key
  where s.player_id = any(p_player_ids)
  order by 1, 2
$$;

-- create or replace keeps the old privileges, but they are restated so this file alone is the proof.
revoke all privileges on function public.player_badges(uuid[]) from public, anon, authenticated;
grant execute on function public.player_badges(uuid[]) to service_role, postgres;
revoke all privileges on function public.displayed_badges(uuid[]) from public, anon, authenticated;
grant execute on function public.displayed_badges(uuid[]) to service_role, postgres;
revoke all privileges on function public.badge_progress(uuid) from public, anon, authenticated;
grant execute on function public.badge_progress(uuid) to service_role, postgres;
revoke all privileges on function public.match_badges(uuid) from public, anon, authenticated;
grant execute on function public.match_badges(uuid) to service_role, postgres;
revoke all privileges on function public.set_badge_slots(uuid, text[]) from public, anon, authenticated;
grant execute on function public.set_badge_slots(uuid, text[]) to service_role, postgres;

-- The migration asserts its own outcome, like 0021 and 0022.
do $$
declare f regprocedure;
begin
  foreach f in array array[
    'public.player_badges(uuid[])'::regprocedure,
    'public.displayed_badges(uuid[])'::regprocedure,
    'public.badge_progress(uuid)'::regprocedure,
    'public.match_badges(uuid)'::regprocedure,
    'public.set_badge_slots(uuid,text[])'::regprocedure
  ] loop
    if has_function_privilege('anon', f, 'execute')
       or has_function_privilege('authenticated', f, 'execute')
       or not has_function_privilege('service_role', f, 'execute')
       or not exists (
         select 1 from pg_proc where oid = f and prosecdef and proconfig @> array['search_path=public']
       )
    then
      raise exception 'unsafe badge function %', f;
    end if;
  end loop;

  if has_table_privilege('anon', 'public.player_badge_slots',
       'select, insert, update, delete, truncate, references, trigger')
     or has_table_privilege('authenticated', 'public.player_badge_slots',
       'select, insert, update, delete, truncate, references, trigger')
     or not (select relrowsecurity from pg_class where oid = 'public.player_badge_slots'::regclass)
  then
    raise exception 'player_badge_slots is open to a browser role';
  end if;
end $$;

commit;
