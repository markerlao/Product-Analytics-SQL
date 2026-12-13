-- a later step can never have more sessions or users than the step before it
select cur.grain, cur.step, cur.reached, prev.reached as prev_reached
from {{ ref('fct_funnel') }} as cur
join {{ ref('fct_funnel') }} as prev
    on cur.grain = prev.grain and cur.step_order = prev.step_order + 1
where cur.reached > prev.reached
