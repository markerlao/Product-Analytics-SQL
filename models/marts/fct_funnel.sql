-- strict rule: a session reaches a step only if it also did every earlier step
with sessions as (

    select
        user_id,
        session_id,
        has_view as reached_view,
        has_view and has_cart as reached_cart,
        has_view and has_cart and has_purchase as reached_purchase
    from {{ ref('int_sessions') }}

),

counts as (

    select 'session' as grain, 1 as step_order, 'view' as step,
        count(*) filter (where reached_view) as reached
    from sessions
    union all
    select 'session', 2, 'cart', count(*) filter (where reached_cart) from sessions
    union all
    select 'session', 3, 'purchase', count(*) filter (where reached_purchase) from sessions
    union all
    -- a user reaches a step if any one of their sessions did
    select 'user', 1, 'view', count(distinct user_id) filter (where reached_view) from sessions
    union all
    select 'user', 2, 'cart', count(distinct user_id) filter (where reached_cart) from sessions
    union all
    select 'user', 3, 'purchase', count(distinct user_id) filter (where reached_purchase)
    from sessions

),

with_prev as (

    select
        *,
        lag(reached) over (partition by grain order by step_order) as prev_reached
    from counts

)

select
    grain,
    step_order,
    step,
    reached,
    reached / nullif(prev_reached, 0) as conversion_from_prev,
    100 * (1 - reached / nullif(prev_reached, 0)) as drop_off_pct
from with_prev
