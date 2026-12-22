select
    cast(location_id as int)          as zone_key,
    cast(zone_name as varchar(60))    as zone_name,
    cast(borough as varchar(30))      as borough,
    cast(service_zone as varchar(20)) as service_zone,
    case when service_zone in ('Airports', 'EWR') then 1 else 0 end as is_airport_zone
from {{ ref('taxi_zones') }}
