-- At least 95% of the trips of each month must pass the quality rules.
-- A lower share usually means the source file changed, so the run stops here.
select trip_month, valid_trips, all_trips
from (
    select
        trip_month,
        sum(case when check_result = 'valid' then trips else 0 end) as valid_trips,
        sum(trips)                                                  as all_trips
    from {{ ref('audit_trip_quality') }}
    group by trip_month
) as monthly
where valid_trips < 0.95 * all_trips
