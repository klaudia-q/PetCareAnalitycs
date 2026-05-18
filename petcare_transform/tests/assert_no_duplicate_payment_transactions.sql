-- Singular test: detects duplicate payment transactions
-- Generator intentionally creates ~2% duplicates as a data quality test scenario.
-- Expected to fail with ~21 records in the synthetic dataset.

select
    transaction_id,
    count(*) as occurrences
from {{ ref('stg_payments') }}
group by transaction_id
having count(*) > 1
