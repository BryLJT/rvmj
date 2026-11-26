begin;

-- ---------------------------------------------------------------------------
-- 0022: achievement badges.
--
-- Three families: games played (50, 100, 150, 200 ended Regular games), total winnings (a running
-- Total score of +500, +1,000, +1,500, +2,000 reached at any point) and one badge per legendary hand
-- the player has won with in an ended Regular game. 8 Fei never earns a badge.
--
-- Approach A (Bryan's choice): badges are NEVER stored. Every read works them out from the game
-- history, so "keep once reached", undo and badges for past play need no code of their own: delete a
-- win, retag it or reopen its game, and the next read no longer finds the badge. The running total is
-- taken over the player's ended Regular games in the order they ended, ties broken by game id, and a
-- step is earned at the first game where it is reached. A badge's earning game is part of the answer,
-- which is how the match result screen knows what a match just earned.
--
-- The only stored data is each player's five chosen slots. No row means automatic: every legendary
-- badge by hand name, then the highest winnings step, then the highest games step, at most five.
-- A saved key that stops being earned shows as an empty slot, and saving it again clears it rather
-- than refusing the whole save.
--
-- Everything is service role only, like 0014 and 0021. The app checks that the caller is the player.
-- ---------------------------------------------------------------------------

create table public.player_badge_slots (
  player_id uuid primary key references public.players(id) on delete cascade,
  slots text[] not null check (cardinality(slots) = 5),
  updated_at timestamptz not null default now()
);
alter table public.player_badge_slots enable row level security;
revoke all on public.player_badge_slots from public, anon, authenticated;
grant all on public.player_badge_slots to service_role;

-- Every badge each player has earned, with the game that earned it. hand_name is null for ladder badges.
create function public.player_badges(p_player_ids uuid[])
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
  legendary as (
    select distinct on (c.player_id, h.id)
           c.player_id, 'legendary_' || h.id as badge_key, h.name as hand_name, g.id as game_id, g.ended_at
    from notable_claims c
    join games g on g.id = c.game_id and g.status = 'ended' and g.variant = 'regular'
    join notable_claim_types t on t.claim_id = c.id
    join notable_hands h on h.id = t.notable_hand_id and h.rarity = 'legendary'
    where c.player_id = any(p_player_ids)
    order by c.player_id, h.id, g.ended_at, g.id
  )
  select * from games_steps
  union all select * from winnings_steps
  union all select * from legendary
$$;

-- What each row shows: the saved slots that are still earned, or the automatic fill. Only filled slots.
create function public.displayed_badges(p_player_ids uuid[])
returns table(player_id uuid, slot int, badge_key text, hand_name text)
language sql stable security definer set search_path = public as $$
  with earned as (
    select * from player_badges(p_player_ids)
  ),
  candidates as (
    select e.player_id, e.badge_key, e.hand_name, 1 as family,
           substr(e.badge_key, length('legendary_') + 1)::uuid as hand_id
    from earned e where e.badge_key like 'legendary\_%'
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

-- Progress towards the ladders: ended Regular games, and the highest running Total score (0 with no games).
create function public.badge_progress(p_player_id uuid)
returns table(games_played int, best_total int)
language sql stable security definer set search_path = public as $$
  select count(*)::int, coalesce(max(r.running), 0)::int
  from (
    select sum(coalesce(gp.final_total, 0)) over (order by g.ended_at, g.id
             rows between unbounded preceding and current row) as running
    from game_players gp
    join games g on g.id = gp.game_id and g.status = 'ended' and g.variant = 'regular'
    where gp.player_id = p_player_id
  ) r
$$;

-- The badges a match earned. Empty unless the game is ended and Regular, because only such games earn.
create function public.match_badges(p_game_id uuid)
returns table(player_id uuid, badge_key text, hand_name text)
language sql stable security definer set search_path = public as $$
  select b.player_id, b.badge_key, b.hand_name
  from player_badges(array(select gp.player_id from game_players gp where gp.game_id = p_game_id)) b
  where b.earned_game_id = p_game_id
$$;

-- Save five slots (a key or null each), or null to go back to automatic.
create function public.set_badge_slots(p_player_id uuid, p_slots text[])
returns void
language plpgsql security definer set search_path = public as $$
declare
  v_earned text[];
  v_saved text[];
  v_slots text[] := array[]::text[];
  v_key text;
begin
  perform 1 from players where id = p_player_id for no key update;
  if not found then raise exception 'no such player'; end if;

  if p_slots is null then
    delete from player_badge_slots where player_id = p_player_id;
    return;
  end if;

  select coalesce(array_agg(b.badge_key), '{}') into v_earned from player_badges(array[p_player_id]) b;
  select slots into v_saved from player_badge_slots where player_id = p_player_id;

  -- A key that is not earned is refused, unless it is already in the saved row: an undo took it
  -- away after the player placed it, so it is cleared to empty instead of blocking the save.
  foreach v_key in array p_slots loop
    if v_key is not null and not (v_key = any(v_earned)) then
      if v_key = any(coalesce(v_saved, '{}')) then
        v_key := null;
      else
        raise exception 'badge not earned';
      end if;
    end if;
    v_slots := array_append(v_slots, v_key);
  end loop;

  if (select count(k) <> count(distinct k) from unnest(v_slots) k) then
    raise exception 'badge placed twice';
  end if;

  if coalesce(array_ndims(p_slots), 0) <> 1 or cardinality(p_slots) <> 5 then
    raise exception 'five slots expected';
  end if;

  insert into player_badge_slots (player_id, slots, updated_at)
  values (p_player_id, v_slots, now())
  on conflict (player_id) do update set slots = excluded.slots, updated_at = excluded.updated_at;
end $$;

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

-- The migration asserts its own outcome, like 0021.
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
