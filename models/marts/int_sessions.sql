-- one row per session. REES46 sessions can have a purchase without a cart event ("buy now"),
-- so the funnel counts a step only if all earlier steps happened in the same session
-- (ordered by step, not by timestamp)
select
    session_id,
    min(user_id) as user_id,
    min(event_at) as started_at,
    bool_or(event_type = 'view') as has_view,
    bool_or(event_type = 'cart') as has_cart,
    bool_or(event_type = 'purchase') as has_purchase,
    coalesce(sum(case when event_type = 'purchase' then price end), 0) as purchase_revenue
from {{ ref('stg_events') }}
group by session_id
