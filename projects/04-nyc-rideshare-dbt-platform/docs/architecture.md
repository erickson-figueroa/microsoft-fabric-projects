# Architecture

![Architecture](../images/architecture.png)

## Data flow

1. **TLC publishes** one Parquet file a month with every Uber and Lyft trip in New York City (about 20 million rows,
   500 MB).
2. **`sjd_01_ingest`** (Python) downloads the new file and stores it unchanged in `Files/raw/tlc/fhvhv/` of the
   lakehouse `lh_rideshare`.
3. **`sjd_02_bronze`** (PySpark) writes it to the Delta table `bronze_fhvhv_trips`, one partition per month, adding
   `trip_month`, `source_file` and `ingested_at`.
4. **dbt** runs on the warehouse `wh_rideshare`. It reads bronze through the lakehouse SQL analytics endpoint,
   validates every trip, builds the star schema and runs 33 tests.
5. **Power BI** reads the marts with a Direct Lake semantic model.
6. **A pipeline** runs steps 2 to 5 every month and emails on failure.
7. **GitHub** tests every change on a sample and publishes the dbt branch that the Fabric dbt job reads.

## Components

| Component | Fabric item | Name | Language |
|---|---|---|---|
| Raw files and bronze | Lakehouse | `lh_rideshare` | |
| Download | Spark Job Definition | `sjd_01_ingest` | Python |
| Bronze load | Spark Job Definition | `sjd_02_bronze` | PySpark |
| Silver and gold | Warehouse | `wh_rideshare` | T-SQL, written as dbt models |
| Transformations and tests | dbt job | `dbt_rideshare` | dbt Core 1.11, `dbt-fabric` adapter |
| Semantic model | Semantic model (Direct Lake) | `sm_rideshare` | DAX |
| Report | Power BI report | `rpt_rideshare` | |
| Orchestration | Data pipeline | `pl_rideshare_monthly` | |
| CI/CD | GitHub Actions, Git integration, deployment pipeline | | YAML |

## Medallion layers

| Layer | Where | What it holds |
|---|---|---|
| Raw | `lh_rideshare` Files | The files exactly as TLC publishes them |
| Bronze | `lh_rideshare` table `bronze_fhvhv_trips` | Same rows and columns as the file, plus load columns |
| Silver | `wh_rideshare` schemas `staging`, `intermediate` | Clean names and types, validated trips, business measures |
| Gold | `wh_rideshare` schema `marts` | Star schema for Power BI |
| Audit | `wh_rideshare` schema `audit` | Trips that passed or failed each rule, per month |

## Data model

```
              dim_date
                 │
dim_company ── fct_trips_hourly ── dim_zone (pickup)
                 │
              fct_trips (detail, same keys)
```

Grain of `fct_trips`: one valid trip. Grain of `fct_trips_hourly`: one day, hour, pickup zone and company.

## Why spark for the load and SQL for the rest

The download and the bronze load move files and write Delta: Python and Spark are the right tools. Everything after
that is joins, filters and aggregations that analysts can read and change: T-SQL in dbt keeps it in one language that
most data teams already know, with tests and lineage on top. The full reasoning is in [decisions.md](decisions.md).

## Security

- The workspace is the security boundary: only its members see the items.
- The dbt job connects to the warehouse with Microsoft Entra ID. GitHub Actions does not need any Fabric credential:
  it tests on DuckDB.
- The GitHub token for the dbt job is a classic personal access token. Give it the shortest expiry you can and store
  it only in the dbt job connection.
- The data is public and has no personal information: TLC does not publish riders, drivers or exact addresses, only
  taxi zones.
