-- Ghost-Desk metrics for the report. Paste one block at a time into Supabase -> SQL Editor -> Run.
-- Each block looks at a window you set on its first line (default: the last 24 hours, the 24 h run).
-- Desk rows and photo checks taken in demo mode are left out (link_stats and room_env have no demo flag:
-- for clean numbers, run the 24 h test with demo mode off).

-- 1. Packet delivery per desk: batches that arrived out of batches sent (gaps in seq are the lost ones).
with w as (select now() - interval '24 hours' as since)
select node_id,
       sum(rx)                                              as received,
       sum(lost)                                            as lost,
       sum(dup)                                             as repeats,
       sum(reboots)                                         as node_restarts,
       round(100.0 * sum(rx) / nullif(sum(rx) + sum(lost), 0), 2) as delivery_pct
from link_stats, w
where created_at >= w.since
group by node_id
order by node_id;

-- 2a. Gateway uptime: the gateway posts a room_env row every minute, so minutes with a row / minutes in the window.
with w as (select now() - interval '24 hours' as since)
select count(distinct date_trunc('minute', created_at))                                   as minutes_with_a_row,
       round(extract(epoch from (now() - w.since)) / 60)                                  as minutes_in_window,
       round(100.0 * count(distinct date_trunc('minute', created_at))
             / (extract(epoch from (now() - w.since)) / 60), 2)                           as gateway_uptime_pct
from room_env, w
where created_at >= w.since
group by w.since;

-- 2b. Desk uptime: share of 10-minute link_stats rows where the desk was reporting.
with w as (select now() - interval '24 hours' as since)
select node_id,
       count(*)                                                        as ten_min_rows,
       round(100.0 * count(*) filter (where not offline) / count(*), 2) as desk_uptime_pct
from link_stats, w
where created_at >= w.since
group by node_id
order by node_id;

-- 2c. Every outage: when each desk went OFFLINE and how long until it came back (demo included: outages are real).
with w as (select now() - interval '24 hours' as since),
ev as (
  select node_id, created_at, reason,
         lead(created_at) over (partition by node_id order by created_at) as next_at,
         lead(reason)     over (partition by node_id order by created_at) as next_reason
  from desk_events
  where node_id > 0 and reason in ('no_reports', 'back_online')
)
select node_id, created_at as went_offline, next_at as back_at,
       round(extract(epoch from (coalesce(next_at, now()) - created_at))) as seconds_offline
from ev, w
where reason = 'no_reports' and created_at >= w.since
order by created_at;

-- 3a. AI accuracy of the cloud photo check, on the photos you labelled (fill photo_checks.truth by hand).
select count(*)                                                      as labelled_photos,
       count(*) filter (where answer = truth)                        as correct,
       round(100.0 * count(*) filter (where answer = truth) / nullif(count(*), 0), 1) as accuracy_pct,
       count(*) filter (where truth in ('person', 'items_only') and answer = 'empty') as false_releases
from photo_checks
where truth is not null and not demo;

-- 3b. Confusion matrix: rows = what was really there, columns = what the model said.
select truth,
       count(*) filter (where answer = 'empty')      as said_empty,
       count(*) filter (where answer = 'person')     as said_person,
       count(*) filter (where answer = 'items_only') as said_items_only,
       count(*) filter (where answer = 'none')       as no_answer
from photo_checks
where truth is not null and not demo
group by truth
order by truth;

-- 4a. Latency of the cloud photo check, mean / min / max over the answered checks; unanswered ones counted apart.
with w as (select now() - interval '24 hours' as since)
select count(*) filter (where http_code = 200)                  as answered,
       round(avg(ms) filter (where http_code = 200))             as mean_ms,
       min(ms) filter (where http_code = 200)                    as min_ms,
       max(ms) filter (where http_code = 200)                    as max_ms,
       count(*) filter (where http_code is distinct from 200)    as unanswered
from photo_checks, w
where created_at >= w.since and not demo;
-- 4b. Gateway -> dashboard latency is measured by the dashboard itself: open its Staff view during a test and
--     read "Gateway to this screen" (mean / min / max over the updates it received).

-- 5. What the desk rule did: seatings, releases, Discord warnings, releases with belongings left.
--    Warnings were logged as 'line_warning' before the switch to Discord (18 Nov 2026); both still count.
with w as (select now() - interval '24 hours' as since)
select node_id,
       count(*) filter (where reason = 'seated')               as sat_down,
       count(*) filter (where reason = 'empty')                as released_clear_desk,
       count(*) filter (where reason = 'items_only')           as away_with_belongings,
       count(*) filter (where reason = 'returned')             as came_back,
       count(*) filter (where reason in ('warning_sent', 'line_warning')) as discord_warnings,
       count(*) filter (where reason = 'timeout_items_left')   as released_belongings_left,
       count(*) filter (where reason = 'timeout')              as released_by_timer,
       count(*) filter (where reason = 'no_ai')                as no_ai_answer
from desk_events, w
where created_at >= w.since and node_id > 0 and not demo
group by node_id
order by node_id;

-- 6. Room over the window: CO2, temperature, light and sound, mean / min / max.
with w as (select now() - interval '24 hours' as since)
select round(avg(co2_ppm)) as co2_mean, min(co2_ppm) as co2_min, max(co2_ppm) as co2_max,
       round(avg(temp_c)::numeric, 1) as temp_mean, round(avg(rh)::numeric) as rh_mean,
       round(avg(lux)) as lux_mean, round(avg(sound_level)) as sound_mean, max(sound_peak) as sound_peak_max
from room_env, w
where created_at >= w.since;
