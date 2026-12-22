-- One row per trip, with clear names and types. No business rules yet.
with source as (

    select * from {{ source('bronze', 'bronze_fhvhv_trips') }}

)

select
    cast(hvfhs_license_num as varchar(10))       as hvfhs_license_num,
    cast(dispatching_base_num as varchar(10))    as dispatching_base_num,
    cast(trip_month as date)                     as trip_month,
    request_datetime,
    on_scene_datetime,
    pickup_datetime,
    dropoff_datetime,
    cast(PULocationID as int)                    as pickup_location_id,
    cast(DOLocationID as int)                    as dropoff_location_id,
    cast(trip_miles as decimal(10, 2))           as trip_miles,
    cast(trip_time as int)                       as trip_seconds,
    cast(base_passenger_fare as decimal(10, 2))  as base_fare,
    cast(tolls as decimal(10, 2))                as tolls,
    cast(bcf as decimal(10, 2))                  as black_car_fund,
    cast(sales_tax as decimal(10, 2))            as sales_tax,
    cast(congestion_surcharge as decimal(10, 2)) as congestion_surcharge,
    cast(coalesce(airport_fee, 0) as decimal(10, 2))         as airport_fee,
    cast(coalesce(cbd_congestion_fee, 0) as decimal(10, 2))  as cbd_congestion_fee,
    cast(tips as decimal(10, 2))                 as tips,
    cast(driver_pay as decimal(10, 2))           as driver_pay,
    case when shared_match_flag = 'Y' then 1 else 0 end    as is_shared_ride,
    case when wav_request_flag = 'Y' then 1 else 0 end     as is_wheelchair_request,
    cast(source_file as varchar(200))            as source_file,
    ingested_at

from source
