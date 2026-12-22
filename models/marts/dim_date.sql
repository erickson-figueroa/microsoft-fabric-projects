-- One row per day that has trips.
with days as (

    select distinct pickup_date as date_key
    from {{ ref('int_trips__enriched') }}

)

select
    date_key,
    cast({{ dbt.date_trunc('month', 'date_key') }} as date)   as month_start,
    cast(year(date_key) as int)                             as year_number,
    cast(month(date_key) as int)                           as month_number,
    cast({{ month_name('date_key') }} as varchar(12))         as month_name,
    cast(day(date_key) as int)                             as day_of_month,
    cast({{ iso_weekday('date_key') }} as int)                as day_of_week,
    cast({{ day_name('date_key') }} as varchar(12))           as day_name,
    case when {{ iso_weekday('date_key') }} in (6, 7) then 1 else 0 end as is_weekend
from days
