-- rating and seller rating by how deep the discount is. rows with a null discount_pct are left
-- out because there's no band to put them in
with banded as (

    select
        *,
        case
            when discount_pct = 0 then 1
            when discount_pct < 25 then 2
            when discount_pct < 50 then 3
            else 4
        end as band_order
    from {{ ref('stg_shopee_products') }}
    where discount_pct is not null

)

select
    band_order,
    case band_order
        when 1 then 'none'
        when 2 then '1-24%'
        when 3 then '25-49%'
        else '50%+'
    end as discount_band,
    count(*) as products,
    count(rating)::double / count(*) as share_rated,
    avg(rating) as avg_rating,
    avg(seller_rating) as avg_seller_rating,
    count(*) filter (where flash_sale)::double / count(*) as share_flash_sale
from banded
group by band_order
