# The dbt project

Everything between the bronze table and the report is SQL in the [`dbt`](../dbt/) folder. dbt turns it into tables
and views in the Fabric Warehouse, in the right order, and tests the result every time it runs.

## Why dbt here

Without dbt, the same work would be a set of stored procedures and a script that runs them in order. dbt adds what
those scripts usually lack:

- **Order from references.** Each model says what it reads with `ref()`, and dbt works out the order.
- **Tests next to the code.** 33 tests run on every build. A failed test stops what depends on it.
- **Documentation and lineage.** `dbt docs generate` builds a site with every model, column and test, and the graph
  from the source to the report.
- **The same code in every environment.** Development, pull request checks and production run the same models
  with different targets.

## Layers

```
bronze_fhvhv_trips (lakehouse)
        │
        ▼
staging.stg_tlc__hvfhv_trips          readable names and types, no business rules
        │
        ▼
intermediate.int_trips__validated     every trip plus the rule it failed, if any
        │                      └──────────► audit.audit_trip_quality
        ▼
intermediate.int_trips__enriched      valid trips with the business measures
        │
        ├──► marts.dim_date
        ▼
marts.fct_trips  (incremental)        one row per valid trip
        │
        ▼
marts.fct_trips_hourly                day × hour × pickup zone × company

seeds: reference.taxi_zones ──► marts.dim_zone
       reference.hvfhs_companies ──► marts.dim_company
```

| Folder | Materialized as | Schema in the warehouse |
|---|---|---|
| `models/staging` | view | `staging` |
| `models/intermediate` | view | `intermediate` |
| `models/marts` | table (fct_trips: incremental) | `marts` |
| `models/audit` | table | `audit` |
| `seeds` | table | `reference` |

The macro [`generate_schema_name`](../dbt/macros/generate_schema_name.sql) keeps those names as they are, so the
warehouse has `marts.fct_trips` and not `dbo_marts.fct_trips`.

## Models

### stg_tlc__hvfhv_trips
Renames the TLC columns (`PULocationID` becomes `pickup_location_id`), sets money columns to `decimal(10,2)`, turns
the `Y`/`N` flags into `1`/`0` and fills the fees that older files do not have with `0`. It does not drop any row.

### int_trips__validated
Applies the data quality rules and writes the first rule each trip fails in `reject_reason`:

| Rule | Why |
|---|---|
| pickup outside file month | each file must hold its own month only |
| dropoff before pickup | clock error |
| zero distance | the trip did not happen or the meter failed |
| distance too long (over 200 miles) | meter error |
| trip too short (under 60 s) or too long (over 4 h) | test rides and meter errors |
| no fare | cancelled or test trip |
| negative driver pay | accounting error |
| unknown zone (zone 264) | the location was not recorded |

The limits live in `dbt_project.yml` under `vars`, so the business can review them in one place. Zone 265, "Outside
of NYC", is **not** rejected: about 1 million trips a month end outside the city, for example in New Jersey, and
they are real trips.

### int_trips__enriched
Keeps the valid trips and adds the measures:

| Measure | Formula |
|---|---|
| `trip_minutes` | trip seconds / 60 |
| `wait_minutes` | minutes from request to pickup. Empty when the request was logged after the pickup |
| `taxes_and_fees` | tolls + black car fund + sales tax + congestion surcharge + airport fee + CBD congestion fee |
| `rider_total` | base fare + taxes and fees + tips |
| `platform_margin` | base fare − driver pay. An estimate of what the platform keeps before its own costs |
| `is_airport_trip` | 1 when the trip paid the airport fee |

### Marts
- `dim_company`, `dim_zone`: from the seeds.
- `dim_date`: one row per day with trips. Monday is day 1.
- `fct_trips`: incremental, `delete+insert` on `trip_month`. Each run rebuilds the latest month it already has and
  adds new ones. A month TLC republishes is replaced, never duplicated.
- `fct_trips_hourly`: the table most report visuals read. 57 times smaller than `fct_trips`.

## Tests

| Test | Where | What it protects |
|---|---|---|
| `unique`, `not_null` | keys of the seeds and dimensions | one row per key |
| `relationships` | every key in `fct_trips` | no trip points to a company, zone or day that does not exist |
| `non_negative` (custom generic test) | fare, driver pay, tips, wait | money and time are never below zero |
| `accepted_values` | `audit_trip_quality.check_result` | a new rule cannot appear without being documented |
| `dbt_hourly_matches_trips` (custom) | `fct_trips_hourly` | the summary holds exactly as many trips as the detail |
| `assert_valid_share_above_95_percent` | audit | stops the run if a file arrives broken |
| `assert_driver_pay_share_in_range` | `fct_trips` | driver pay between 50% and 100% of the fare per company and month |

## Runs on two engines

The same models run on the Fabric Warehouse (T-SQL) in production and on DuckDB in the pull request checks. Three
things make that possible:

1. dbt's own cross-database macros: `dbt.dateadd`, `dbt.datediff`, `dbt.date_trunc`.
2. Four small macros in [`cross_db.sql`](../dbt/macros/cross_db.sql) for the hour, the day name, the month name and
   the weekday. Each one compiles to `datepart`/`datename` on Fabric and to the DuckDB function elsewhere.
3. Plain SQL everywhere else: `CASE`, `CAST`, `year()`, `month()`, `day()` and `coalesce` mean the same in both.

No dbt packages are used, so the project has nothing to download at run time.

## Run it

| Where | Command |
|---|---|
| Your machine, sample on DuckDB | `dbt build --profiles-dir ../ci` |
| Your machine, Fabric warehouse | `dbt build --target dev` (after `az login`) |
| Fabric | dbt job `dbt_rideshare`, command **build** |
| Docs site | `dbt docs generate && dbt docs serve` |
