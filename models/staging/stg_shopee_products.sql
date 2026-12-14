-- the shopee_path var points at the loader's parquet, the seed is the default for CI
with source as (

    {% if var('shopee_path', '') != '' %}
    select * from read_parquet('{{ var("shopee_path") }}')
    {% else %}
    select * from {{ ref('sample_shopee_products') }}
    {% endif %}

)

select
    cast(product_id as bigint) as product_id,
    currency,
    replace(domain, 'https://', '') as market,
    cast(final_price as double) as final_price,
    cast(discount_pct as double) as discount_pct,
    cast(rating as double) as rating,
    -- seller_rating 0 means the seller has no rating yet, not a bad one
    nullif(cast(seller_rating as double), 0) as seller_rating,
    cast(flash_sale as boolean) as flash_sale
from source
