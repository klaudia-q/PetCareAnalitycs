with source as (
    select * from {{ source('petcare', 'order_items') }}
),

renamed as (
    select
        id              as order_item_id,
        order_id,
        service_id,
        price_at_transaction
    from source
)

select * from renamed
