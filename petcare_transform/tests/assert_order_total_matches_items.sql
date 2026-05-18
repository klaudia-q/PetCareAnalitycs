-- Test wykrywa zamówienia gdzie total_price nie zgadza się z sumą pozycji
-- Generator celowo wprowadza 5% błędnych cen - ten test powinien je znaleźć
-- Jeśli zwróci wiersze = test nie przeszedł (znalazł anomalie)
-- Tolerancja 1 zł na zaokrąglenia

select
    o.order_id,
    o.total_price,
    sum(oi.price_at_transaction)                            as items_total,
    abs(o.total_price - sum(oi.price_at_transaction))       as discrepancy
from {{ ref('stg_orders') }} o
join {{ ref('stg_order_items') }} oi on o.order_id = oi.order_id
group by o.order_id, o.total_price
having abs(o.total_price - sum(oi.price_at_transaction)) > 1
