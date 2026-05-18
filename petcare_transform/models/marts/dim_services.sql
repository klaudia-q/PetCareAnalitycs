-- Wymiar usług: każdy wiersz = jedna usługa
-- Wzbogacony o liczbę zamówień i przychód per usługa

with services as (
    select * from {{ ref('stg_services') }}
),

order_items as (
    select * from {{ ref('stg_order_items') }}
),

service_stats as (
    select
        oi.service_id,
        count(*)                                                as times_ordered,
        sum(case when o.order_status = 'completed'
                  then oi.price_at_transaction
                  else 0 end)                                   as total_revenue
    from {{ ref('stg_order_items') }} oi
    left join {{ ref('fct_orders') }} o on oi.order_id = o.order_id
    group by oi.service_id
),

final as (
    select
        s.service_id,
        s.service_name,
        s.category,
        s.category_en,
        s.price,
        s.duration,

        -- statystyki popularności
        coalesce(st.times_ordered, 0)       as times_ordered,
        coalesce(st.total_revenue, 0)       as total_revenue,

        -- przychód na minutę (efektywność usługi)
        case
            when s.duration > 0
            then round(s.price / s.duration, 2)
            else 0
        end as revenue_per_minute

    from services s
    left join service_stats st on s.service_id = st.service_id
)

select * from final
