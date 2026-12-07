-- Ghost-Desk Supabase schema. Paste into Supabase -> SQL Editor -> Run. Safe to run again after an update:
-- it only adds what is missing and never deletes data.
-- The gateway writes with the anon key; RLS lets anon insert data rows, read everything,
-- and change only settings (the dashboard's demo-mode switch). No Edge Functions.
-- Every row carries the gateway's own clock in created_at once it has synced (NTP), so rows uploaded late
-- after an internet outage keep their real time. cloud/metrics.sql turns these tables into the report's numbers.

create table if not exists desk_events (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  node_id     smallint not null,          -- 1 = D01, 2 = D02; 0 = the gateway itself (boot rows)
  state       text not null,              -- FREE | IN_USE | AWAY | OFFLINE | BOOT
  prev_state  text,
  reason      text,                       -- seated, empty, items_only, camera_sees_person, no_ai, returned,
                                          -- warning_sent (line_warning before 18 Nov 2026), timeout, timeout_items_left,
                                          -- no_reports, back_online, node_joined, node_rebooted, gateway_boot,
                                          -- gateway_boot_brownout
  absent_s    integer,                    -- seconds since the desk last saw someone
  ai_class    text,                       -- latest cloud photo answer: empty | person | items_only | none
  presence    real,                       -- presence score 0..1 from the baseline or the model
  demo        boolean not null default false
);
create index if not exists desk_events_node_time on desk_events (node_id, created_at desc);

create table if not exists room_env (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  co2_ppm     integer,
  temp_c      real,
  rh          real,
  lux         real,
  sound_level integer,                    -- mean peak-to-peak ADC counts over the minute (relative)
  sound_peak  integer
);

-- Packet delivery: one row per desk every 10 minutes, counts for those 10 minutes.
create table if not exists link_stats (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  node_id     smallint not null,
  rx          integer not null,           -- batches received (one a second when all is well)
  lost        integer not null,           -- batches that never arrived, from gaps in seq
  dup         integer not null default 0, -- the same batch again (its acknowledgement was lost)
  reboots     integer not null default 0, -- node restarts seen (power dips show up here)
  offline     boolean not null default false
);

-- AI accuracy: one row per desk photo the cloud model looked at. Fill truth in by hand in the Table Editor
-- (empty | person | items_only) for the photos you checked, then run cloud/metrics.sql.
create table if not exists photo_checks (
  id          bigint generated always as identity primary key,
  created_at  timestamptz not null default now(),
  node_id     smallint not null,
  answer      text not null,              -- empty | person | items_only | none (no answer)
  http_code   integer,                    -- 200 = answered; 0 or negative = no connection
  ms          integer,                    -- time the cloud took
  photo_bytes integer,
  manual      boolean not null default false,  -- asked for with "snap" on the Serial Monitor
  demo        boolean not null default false,
  truth       text                        -- what was really there, filled in by you
);

create table if not exists settings (
  id         integer primary key,
  demo_mode  boolean not null default false
);
insert into settings (id, demo_mode) values (1, false) on conflict (id) do nothing;

-- Current state of every desk, for the room map: the latest real state row per node.
create or replace view desk_status as
select distinct on (node_id) node_id, state, reason, absent_s, ai_class, created_at
from desk_events
where node_id > 0 and state in ('FREE', 'IN_USE', 'AWAY', 'OFFLINE')
order by node_id, created_at desc;

alter table desk_events enable row level security;
alter table room_env enable row level security;
alter table settings enable row level security;
alter table link_stats enable row level security;
alter table photo_checks enable row level security;

drop policy if exists "read desk_events" on desk_events;
drop policy if exists "insert desk_events" on desk_events;
drop policy if exists "read room_env" on room_env;
drop policy if exists "insert room_env" on room_env;
drop policy if exists "read settings" on settings;
drop policy if exists "update settings" on settings;
drop policy if exists "read link_stats" on link_stats;
drop policy if exists "insert link_stats" on link_stats;
drop policy if exists "read photo_checks" on photo_checks;
drop policy if exists "insert photo_checks" on photo_checks;

create policy "read desk_events"   on desk_events for select to anon using (true);
create policy "insert desk_events" on desk_events for insert to anon with check (true);
create policy "read room_env"      on room_env    for select to anon using (true);
create policy "insert room_env"    on room_env    for insert to anon with check (true);
create policy "read settings"      on settings    for select to anon using (true);
create policy "update settings"    on settings    for update to anon using (id = 1) with check (id = 1);
create policy "read link_stats"    on link_stats  for select to anon using (true);
create policy "insert link_stats"  on link_stats  for insert to anon with check (true);
create policy "read photo_checks"  on photo_checks for select to anon using (true);
create policy "insert photo_checks" on photo_checks for insert to anon with check (true);

-- The anon role needs table rights too (new Supabase projects don't always grant them by default).
grant select, insert on desk_events, room_env, link_stats, photo_checks to anon;
grant select, update on settings to anon;

-- Realtime pushes new desk rows and the demo switch to the dashboard (added once; running again is fine).
do $$
begin
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'desk_events') then
    alter publication supabase_realtime add table desk_events;
  end if;
  if not exists (select 1 from pg_publication_tables where pubname = 'supabase_realtime' and tablename = 'settings') then
    alter publication supabase_realtime add table settings;
  end if;
end $$;
