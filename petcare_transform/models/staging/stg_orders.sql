with source as (
    select * from {{ source('petcare', 'orders') }}
),

renamed as (
    select
        order_id,
        user_id,
        cast(order_date as timestamp) as order_date,
        total_price,
        status,
        -- normalizacja statusów
        case status
            when 'Nowe'         then 'new'
            when 'W realizacji' then 'in_progress'
            when 'Zrealizowane' then 'completed'
            when 'Anulowane'    then 'cancelled'
            else 'unknown'
        end as status_en
    from source
)

select * from renamed
