-- How many trips each month passed or failed the rules, and why. Read it after every run.
select
    trip_month,
    coalesce(reject_reason, 'valid') as check_result,
    count(*)                         as trips
from {{ ref('int_trips__validated') }}
group by trip_month, coalesce(reject_reason, 'valid')
