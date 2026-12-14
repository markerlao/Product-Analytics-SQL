-- one row per currency. prices are only comparable inside one currency, so nothing here
-- adds prices across markets. discount_pct is null when the initial price is unknown
select
    currency,
    min(market) as market,
    count(*) as products,
    median(final_price) as median_price,
    count(*) filter (where discount_pct > 0)::double / count(*) as share_discounted,
    avg(discount_pct) filter (where discount_pct > 0) as avg_discount_when_discounted,
    count(rating)::double / count(*) as share_rated,
    avg(rating) as avg_rating,
    count(*) filter (where flash_sale)::double / count(*) as share_flash_sale
from {{ ref('stg_shopee_products') }}
group by currency
