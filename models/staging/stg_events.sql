-- the events_path var points at the real sampled parquet, the seed is the default for CI.
-- the ref sits in the else branch only, so the default build still sees it in the DAG
with source as (

    {% if var('events_path', '') != '' %}
    select * from read_parquet('{{ var("events_path") }}')
    {% else %}
    select * from {{ ref('sample_events') }}
    {% endif %}

),

cleaned as (

    select
        -- raw times look like '2019-11-01 00:00:02 UTC', drop the suffix before parsing
        cast(replace(event_time, ' UTC', '') as timestamp) as event_at,
        event_type,
        cast(product_id as bigint) as product_id,
        cast(category_id as bigint) as category_id,
        nullif(trim(category_code), '') as category_code,
        nullif(trim(brand), '') as brand,
        cast(price as double) as price,
        cast(user_id as bigint) as user_id,
        user_session as session_id
    from source

)

-- distinct because the raw export repeats some rows
select distinct * from cleaned
