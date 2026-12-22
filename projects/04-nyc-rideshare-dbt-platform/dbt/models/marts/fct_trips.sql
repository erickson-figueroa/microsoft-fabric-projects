{{
  config(
    materialized='incremental',
    incremental_strategy='delete+insert',
    unique_key='trip_month'
  )
}}
-- One row per valid trip. Loaded month by month: each run rebuilds the latest month it already has
-- and adds any new month, so a file that TLC republishes is picked up without duplicates.
select
    hvfhs_license_num  as company_key,
    pickup_location_id as pickup_zone_key,
    dropoff_location_id as dropoff_zone_key,
    pickup_date        as date_key,
    pickup_hour,
    trip_month,
    pickup_datetime,
    trip_miles,
    trip_minutes,
    wait_minutes,
    base_fare,
    taxes_and_fees,
    tips,
    rider_total,
    driver_pay,
    platform_margin,
    is_shared_ride,
    is_wheelchair_request,
    is_airport_trip
from {{ ref('int_trips__enriched') }}

{% if is_incremental() %}
where trip_month >= (select max(trip_month) from {{ this }})
{% endif %}
