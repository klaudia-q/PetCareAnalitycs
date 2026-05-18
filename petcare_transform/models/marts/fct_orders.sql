-- Tabela faktów: każdy wiersz = jedno zamówienie
-- Łączymy zamówienia z płatnościami żeby wiedzieć czy zamówienie zostało opłacone

with orders as (
    select * from {{ ref('stg_orders') }}
),

payments as (
    select * from {{ ref('stg_payments') }}
),

-- Dla każdego zamówienia bierzemy tylko jedną płatność (ostatnią zrealizowaną)
-- bo w danych mogą być duplikaty (celowe anomalie z generatora)
payments_deduped as (
    select
        order_id,
        amount          as payment_amount,
        payment_method,
        payment_method_en,
        status_en       as payment_status,
        payment_date
    from (
        select *,
            row_number() over (
                partition by order_id
                order by payment_date desc
            ) as rn
        from payments
        where status_en = 'completed'
    )
    where rn = 1
),

final as (
    select
        o.order_id,
        o.user_id,
        o.order_date,
        o.total_price,
        o.status_en                                         as order_status,
        p.payment_amount,
        p.payment_method_en,
        p.payment_status,
        p.payment_date,

        -- czy zamówienie ma opłaconą płatność?
        case when p.order_id is not null then true else false end as is_paid,

        -- różnica między ceną zamówienia a płatnością (wykrywa anomalie)
        round(o.total_price - coalesce(p.payment_amount, 0), 2) as price_discrepancy

    from orders o
    left join payments_deduped p on o.order_id = p.order_id
)

select * from final
