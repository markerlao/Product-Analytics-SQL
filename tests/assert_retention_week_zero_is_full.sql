-- everyone is active in their own cohort week, and a rate has to stay between 0 and 1
select cohort_week, week_number, cohort_users, active_users, retention_rate
from {{ ref('fct_retention') }}
where (week_number = 0 and active_users <> cohort_users)
    or retention_rate < 0
    or retention_rate > 1
