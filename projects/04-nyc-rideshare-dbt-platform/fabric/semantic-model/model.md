# Semantic model: sm_rideshare

**Direct Lake** model on the `wh_rideshare` warehouse. Power BI reads the Delta tables that dbt builds, with no import
and no scheduled copy of the data.

## Tables

| Table | Source | Rows (Aug and Sep 2026) | Role |
|---|---|---|---|
| fct_trips_hourly | `marts.fct_trips_hourly` | 728,655 | Fact. Trips and money by day, hour, pickup zone and company |
| fct_trips | `marts.fct_trips` | 41,454,990 | Fact for drill through to single trips. Optional |
| dim_date | `marts.dim_date` | 61 | Calendar. Mark it as date table on `date_key` |
| dim_zone | `marts.dim_zone` | 265 | Pickup zone, borough and service zone |
| dim_company | `marts.dim_company` | 4 | Uber, Lyft and the license holders that no longer report |
| audit_trip_quality | `audit.audit_trip_quality` | 16 | Data quality page |

Most visuals read `fct_trips_hourly`: it is 57 times smaller than the trip table, so the report stays fast even on a
small capacity.

## Relationships

All single direction, many to one:

| From | To |
|---|---|
| fct_trips_hourly[date_key] | dim_date[date_key] |
| fct_trips_hourly[pickup_zone_key] | dim_zone[zone_key] |
| fct_trips_hourly[company_key] | dim_company[company_key] |
| fct_trips[date_key] | dim_date[date_key] |
| fct_trips[pickup_zone_key] | dim_zone[zone_key] |
| fct_trips[company_key] | dim_company[company_key] |

## Settings

- Hide every key column and the raw money columns; people use the measures in [measures.dax](measures.dax).
- Sort `dim_date[month_name]` by `month_number` and `dim_date[day_name]` by `day_of_week`.
- Format the money measures as currency (USD) and the share measures as percentages with one decimal.
