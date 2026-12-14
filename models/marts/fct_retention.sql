-- weekly cohort retention. calendar weeks start on Monday, so the first and last weeks in the
-- data can be partial. the first cohort also holds users who were active before the data starts
with activity as (

    select distinct
        user_id,
        date_trunc('week', event_at)::date as activity_week
    from {{ ref('stg_events') }}

),

cohorts as (

    select user_id, min(activity_week) as cohort_week
    from activity
    group by user_id

),

cohort_sizes as (

    select cohort_week, count(*) as cohort_users
    from cohorts
    group by cohort_week

),

last_week as (

    select max(activity_week) as last_week from activity

),

-- one row per cohort and week, up to the last week in the data. later cohorts can't see
-- the later weeks yet, so those rows don't exist instead of showing 0
grid as (

    select
        cohort_sizes.cohort_week,
        cohort_sizes.cohort_users,
        unnest(range(date_diff('week', cohort_sizes.cohort_week, last_week.last_week) + 1))
            as week_number
    from cohort_sizes
    cross join last_week

),

active_counts as (

    select
        cohorts.cohort_week,
        date_diff('week', cohorts.cohort_week, activity.activity_week) as week_number,
        count(*) as active_users
    from activity
    inner join cohorts on activity.user_id = cohorts.user_id
    group by 1, 2

)

select
    grid.cohort_week,
    grid.week_number,
    grid.cohort_users,
    coalesce(active_counts.active_users, 0) as active_users,
    coalesce(active_counts.active_users, 0)::double / grid.cohort_users as retention_rate
from grid
left join active_counts
    on grid.cohort_week = active_counts.cohort_week
    and grid.week_number = active_counts.week_number
