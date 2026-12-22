-- Drivers usually earn between 50% and 100% of the base fare per company and month.
-- Outside that range something is wrong with the data or with the formula.
select company_key, trip_month, driver_share
from (
    select
        company_key,
        trip_month,
        sum(driver_pay) * 1.0 / nullif(sum(base_fare), 0) as driver_share
    from {{ ref('fct_trips') }}
    group by company_key, trip_month
) as shares
where driver_share not between 0.5 and 1.0
