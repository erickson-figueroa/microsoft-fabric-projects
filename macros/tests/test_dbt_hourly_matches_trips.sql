{# The hourly table must hold exactly as many trips as the trip table. #}
{% test dbt_hourly_matches_trips(model) %}
with hourly as (select sum(trips) as n from {{ model }}),
     detail as (select count(*) as n from {{ ref('fct_trips') }})
select hourly.n as hourly_trips, detail.n as detail_trips
from hourly cross join detail
where hourly.n <> detail.n
{% endtest %}
