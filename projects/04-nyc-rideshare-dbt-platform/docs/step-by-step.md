# Step by step guide

Follow these steps in order. Each step ends with a check so you know it worked before you move on.

| Step | What you do | Time |
|---|---|---|
| 1 | Create the workspace and its items | 10 min |
| 2 | Download the trip files with a Spark job | 15 min |
| 3 | Load the bronze table with a Spark job | 10 min |
| 4 | Try the dbt project on your machine | 15 min |
| 5 | Connect GitHub and publish the dbt branch | 10 min |
| 6 | Create the dbt job in Fabric and run it | 15 min |
| 7 | Build the Direct Lake semantic model | 15 min |
| 8 | Build the Power BI report | 25 min |
| 9 | Automate with a pipeline | 10 min |
| 10 | Deploy to production | 15 min |
| 11 | Measure the cost | 5 min |

What you need: a Fabric capacity (a trial or F2 is enough), a Microsoft Entra ID account with Fabric enabled, a
GitHub account, and Python 3.10 or later on your machine.

---

## 1. Create the workspace and its items

1. Create the workspace `ws-rideshare-dev` and assign it to your capacity.
2. In the workspace, create:
   - Lakehouse `lh_rideshare`. Leave **Lakehouse schemas** off.
   - Warehouse `wh_rideshare`.

Both items must be in the **same workspace**: dbt runs on the warehouse and reads the lakehouse with a
cross-database query (`lh_rideshare.dbo.bronze_fhvhv_trips`).

**Check:** the workspace shows the lakehouse, its SQL analytics endpoint and the warehouse.

## 2. Download the trip files with a Spark job

1. Create a Spark Job Definition named `sjd_01_ingest`.
2. Upload [`fabric/spark-jobs/sjd_01_ingest.py`](../fabric/spark-jobs/sjd_01_ingest.py) as the main definition file.
3. In **Lakehouse reference**, add `lh_rideshare` as the default lakehouse.
4. In **Command line arguments**, write `--months 2026-08` and run the job.

The job streams the file from the public TLC site to the Spark driver and copies it to
`Files/raw/tlc/fhvhv/fhvhv_tripdata_2026-08.parquet`. It takes a few minutes: the file is about 500 MB.

**Check:** in the lakehouse, `Files/raw/tlc/fhvhv` holds the August file. Run the job again: the log says
`already in the lakehouse, skipped`.

## 3. Load the bronze table with a Spark job

1. Create a Spark Job Definition named `sjd_02_bronze` with
   [`fabric/spark-jobs/sjd_02_bronze.py`](../fabric/spark-jobs/sjd_02_bronze.py) and the same default lakehouse.
2. Run it without arguments. It loads every file in the raw folder whose month is not in the table yet.

**Check:** the table `bronze_fhvhv_trips` exists with **20,493,480** rows for `trip_month = 2026-08-01`. In the SQL
analytics endpoint:

```sql
SELECT trip_month, COUNT(*) AS trips
FROM dbo.bronze_fhvhv_trips
GROUP BY trip_month;
```

## 4. Try the dbt project on your machine

You can run the whole dbt project on your laptop with DuckDB and a sample of 6,000 real trips. This is the same
check that GitHub runs on every pull request.

```bash
cd projects/04-nyc-rideshare-dbt-platform/dbt
python -m venv .venv && source .venv/bin/activate
pip install "dbt-core~=1.11" dbt-duckdb duckdb

export DBT_DUCKDB_PATH=ci.duckdb
python ../ci/build_bronze_duckdb.py --db ci.duckdb ../ci/sample/fhvhv_tripdata_2026-08.parquet
dbt build --profiles-dir ../ci
```

Read [dbt-project.md](dbt-project.md) while it runs: it explains every model and test.

**Check:** `Done. PASS=44 WARN=0 ERROR=0`.

To run against your Fabric warehouse from your machine, install `dbt-fabric` and the ODBC Driver 18 for SQL Server,
copy [`profiles.example.yml`](../dbt/profiles.example.yml) to `~/.dbt/profiles.yml`, put your warehouse SQL endpoint
in `host`, run `az login` and then `dbt build --target dev`.

## 5. Connect GitHub and publish the dbt branch

The Fabric dbt job reads a GitHub repository and needs `dbt_project.yml` at the root of what it reads. This
repository holds many projects, so the workflow
[`.github/workflows/dbt-04-nyc-rideshare.yml`](../../../.github/workflows/dbt-04-nyc-rideshare.yml) publishes the
`dbt` folder on its own branch, `dbt/04-nyc-rideshare`, every time the tests pass on `main`.

1. Fork this repository, or copy the project into your own.
2. Push a change to `main` under `projects/04-nyc-rideshare-dbt-platform/` (or run the workflow by hand).
3. Create a **classic** personal access token with the `repo` scope. The dbt job only accepts classic tokens for now.

**Check:** the branch `dbt/04-nyc-rideshare` exists and has `dbt_project.yml` at its root.

## 6. Create the dbt job in Fabric and run it

1. In `ws-rideshare-dev`, create a **dbt job** named `dbt_rideshare`.
2. Connect it to your GitHub repository, branch `dbt/04-nyc-rideshare`, with the token from step 5.
3. In the adapter settings, choose **DataWarehouse**, the warehouse `wh_rideshare` and the schema `dbo`. Check
   **Seed data** so `dbt build` loads the two seed files.
4. Run it with the command **build**.

dbt creates the schemas `reference`, `staging`, `intermediate`, `marts` and `audit` in the warehouse and runs the 33
tests. The first run builds August.

**Check:** the run ends with every node green. In the warehouse:

```sql
SELECT check_result, trips FROM audit.audit_trip_quality ORDER BY trips DESC;
```

shows **20,487,846** valid trips for August.

### Incremental load

Download and load September (steps 2 and 3 with `--months 2026-09`), then run the dbt job again.
`marts.fct_trips` only rebuilds August (the latest month it had) and adds September. Run the dbt job a third time:
the counts do not change.

**Check:**

```sql
SELECT trip_month, COUNT(*) AS trips FROM marts.fct_trips GROUP BY trip_month ORDER BY trip_month;
```

| trip_month | trips |
|---|---|
| 2026-08-01 | 20,487,846 |
| 2026-09-01 | 20,967,144 |

## 7. Build the Direct Lake semantic model

1. Open the warehouse and select **New semantic model**. Name it `sm_rideshare`.
2. Add `marts.fct_trips_hourly`, `marts.dim_date`, `marts.dim_zone`, `marts.dim_company` and
   `audit.audit_trip_quality`.
3. Create the relationships and settings in [model.md](../fabric/semantic-model/model.md).
4. Create the measures in [measures.dax](../fabric/semantic-model/measures.dax).

**Check:** in the model, `Trips` for September is 20,967,144 and `Platform Take %` is 22.4%.

## 8. Build the Power BI report

Build the four pages described in [report.md](report.md): market, driver economics, service and data quality.

**Check:** the market page shows Uber with 73.5% of September trips.

## 9. Automate with a pipeline

Create `pl_rideshare_monthly` as described in [pipeline.md](../fabric/pipeline/pipeline.md): the two Spark jobs, a
short wait, the dbt job and the model refresh, with an email on failure. Schedule it monthly.

**Check:** run it by hand. Every activity ends in green and, with no new month, no row count changes.

## 10. Deploy to production

Follow [cicd.md](cicd.md): Git integration for the workspace, a deployment pipeline from `ws-rideshare-dev` to
`ws-rideshare-prod`, and the GitHub workflow that tests every pull request.

**Check:** a pull request that breaks a test shows a red check in GitHub and cannot be merged.

## 11. Measure the cost

Open the **Microsoft Fabric Capacity Metrics** app and filter by `ws-rideshare-dev`. See
[cost-control.md](cost-control.md) for what consumes capacity in this project and how to keep it low.
