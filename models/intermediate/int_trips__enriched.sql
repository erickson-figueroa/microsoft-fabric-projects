-- Valid trips with the measures the business asked for.
with valid_trips as (

    select * from {{ ref('int_trips__validated') }}
    where reject_reason is null

)

select
    hvfhs_license_num,
    trip_month,
    cast(pickup_datetime as date)                                   as pickup_date,
    {{ hour_of('pickup_datetime') }}                                as pickup_hour,
    pickup_datetime,
    pickup_location_id,
    dropoff_location_id,
    trip_miles,
    round(trip_seconds / 60.0, 2)                                   as trip_minutes,
    -- some requests are logged after the pickup (rides booked on the spot): no wait time for those
    case when request_datetime <= pickup_datetime
         then round({{ dbt.datediff('request_datetime', 'pickup_datetime', 'second') }} / 60.0, 2)
    end                                                             as wait_minutes,
    base_fare,
    tolls + black_car_fund + sales_tax + congestion_surcharge
        + airport_fee + cbd_congestion_fee                          as taxes_and_fees,
    tips,
    -- what the rider paid in total, tip included
    base_fare + tolls + black_car_fund + sales_tax + congestion_surcharge
        + airport_fee + cbd_congestion_fee + tips                   as rider_total,
    driver_pay,
    -- estimate of what the platform keeps from the fare before its own costs
    base_fare - driver_pay                                          as platform_margin,
    is_shared_ride,
    is_wheelchair_request,
    case when airport_fee > 0 then 1 else 0 end                     as is_airport_trip

from valid_trips
