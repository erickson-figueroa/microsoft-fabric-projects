-- Trips summed by day, hour, pickup zone and company. Most report visuals read this table.
select
    date_key,
    pickup_hour,
    pickup_zone_key,
    company_key,
    count(*)                    as trips,
    sum(trip_miles)             as trip_miles,
    sum(trip_minutes)           as trip_minutes,
    sum(wait_minutes)           as wait_minutes,
    count(wait_minutes)         as trips_with_wait,
    sum(base_fare)              as base_fare,
    sum(taxes_and_fees)         as taxes_and_fees,
    sum(tips)                   as tips,
    sum(rider_total)            as rider_total,
    sum(driver_pay)             as driver_pay,
    sum(platform_margin)        as platform_margin,
    sum(is_shared_ride)         as shared_trips,
    sum(is_airport_trip)        as airport_trips,
    sum(case when tips > 0 then 1 else 0 end) as tipped_trips
from {{ ref('fct_trips') }}
group by date_key, pickup_hour, pickup_zone_key, company_key
