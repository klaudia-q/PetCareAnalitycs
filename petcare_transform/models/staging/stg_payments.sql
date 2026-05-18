with source as (
    select * from {{ source('petcare', 'payments') }}
),

renamed as (
    select
        id          as payment_id,
        order_id,
        amount,
        cast(payment_date as timestamp) as payment_date,
        payment_method,
        status,
        transaction_id,

        case status
            when 'Zrealizowana' then 'completed'
            when 'Anulowana'    then 'cancelled'
            when 'Oczekująca'   then 'pending'
            when 'Zwrócona'     then 'refunded'
            else 'unknown'
        end as status_en,

        case payment_method
            when 'Karta kredytowa' then 'card'
            when 'Gotówka'         then 'cash'
            when 'BLIK'            then 'blik'
            when 'Przelew'         then 'bank_transfer'
            else 'unknown'
        end as payment_method_en

    from source
)

select * from renamed
