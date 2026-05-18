-- Wymiar klientów: każdy wiersz = jeden klient
-- Wzbogacony o statystyki zamówień (ile zamówił, ile wydał)

with users as (
    select * from {{ ref('stg_users') }}
),

orders as (
    select * from {{ ref('fct_orders') }}
),

user_stats as (
    select
        user_id,
        count(order_id)                         as total_orders,
        sum(total_price)                        as total_spent,
        min(order_date)                         as first_order_date,
        max(order_date)                         as last_order_date,
        count(case when order_status = 'completed' then 1 end) as completed_orders,
        count(case when order_status = 'cancelled' then 1 end) as cancelled_orders
    from orders
    group by user_id
),

final as (
    select
        u.user_id,
        u.full_name,
        u.email,
        u.date_of_birth,
        u.phone_number,
        u.created_at,

        -- statystyki zamówień
        coalesce(s.total_orders, 0)         as total_orders,
        coalesce(s.total_spent, 0)          as total_spent,
        s.first_order_date,
        s.last_order_date,
        coalesce(s.completed_orders, 0)     as completed_orders,
        coalesce(s.cancelled_orders, 0)     as cancelled_orders,

        -- segmentacja klientów po wydatkach
        case
            when coalesce(s.total_spent, 0) = 0        then 'no_orders'
            when coalesce(s.total_spent, 0) < 500      then 'low'
            when coalesce(s.total_spent, 0) < 2000     then 'medium'
            else 'high'
        end as customer_segment

    from users u
    left join user_stats s on u.user_id = s.user_id
)

select * from final
