-- quartiles inside each market because currencies can't be compared. quartile 1 is the
-- cheapest quarter of its own market, then the quartiles are stacked across markets
with ranked as (

    select
        *,
        ntile(4) over (partition by currency order by final_price, product_id) as price_quartile
    from {{ ref('stg_shopee_products') }}

)

select
    price_quartile,
    count(*) as products,
    count(rating)::double / count(*) as share_rated,
    avg(rating) as avg_rating,
    count(*) filter (where discount_pct > 0)::double / count(*) as share_discounted,
    avg(discount_pct) as avg_discount_pct
from ranked
group by price_quartile
