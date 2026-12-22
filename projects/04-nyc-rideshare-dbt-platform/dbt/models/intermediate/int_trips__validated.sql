-- Applies the data quality rules. Every trip stays here with the reason it was rejected, if any,
-- so the audit model can count rejections and the fact table keeps only valid trips.
with trips as (

    select * from {{ ref('stg_tlc__hvfhv_trips') }}

)

select
    trips.*,
    case
        when pickup_datetime < trip_month
          or pickup_datetime >= {{ dbt.dateadd('month', 1, 'trip_month') }}  then 'pickup outside file month'
        when dropoff_datetime <= pickup_datetime                              then 'dropoff before pickup'
        when trip_miles <= 0                                                  then 'zero distance'
        when trip_miles > {{ var('max_trip_miles') }}                         then 'distance too long'
        when trip_seconds < {{ var('min_trip_seconds') }}                     then 'trip too short'
        when trip_seconds > {{ var('max_trip_seconds') }}                     then 'trip too long'
        when base_fare <= 0                                                   then 'no fare'
        when driver_pay < 0                                                   then 'negative driver pay'
        -- zone 265 is "Outside of NYC" (for example a ride to New Jersey): a real trip, kept.
        -- zone 264 is "Unknown": the meter did not record where the trip was.
        when pickup_location_id not between 1 and 265 or pickup_location_id = 264
          or dropoff_location_id not between 1 and 265 or dropoff_location_id = 264 then 'unknown zone'
    end as reject_reason

from trips
