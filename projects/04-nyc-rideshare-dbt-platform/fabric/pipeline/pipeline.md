# Pipeline: pl_rideshare_monthly

Loads the newest month TLC has published, rebuilds the dbt models and refreshes the report. It stops at the first
error and sends an email.

```
sjd_01_ingest  ->  sjd_02_bronze  ->  Wait 60 s  ->  dbt_rideshare (build)  ->  Refresh sm_rideshare
      |                 |                                  |                          |
      +-----------------+----------------------------------+--------------------------+--> on failure: email alert
```

## Activities

| # | Activity | Type | Settings |
|---|---|---|---|
| 1 | Download month | Spark job definition | `sjd_01_ingest`, default lakehouse `lh_rideshare`. No arguments: it finds the latest month TLC published |
| 2 | Load bronze | Spark job definition | `sjd_02_bronze`, runs on success of 1. No arguments: it loads only the months not in the table yet |
| 3 | Let the SQL endpoint catch up | Wait | 60 seconds, runs on success of 2 |
| 4 | Transform and test | dbt job | `dbt_rideshare`, Option **build**, runs on success of 3 |
| 5 | Refresh model | Semantic model refresh | `sm_rideshare`, runs on success of 4 |
| 6 | Failure alert | Office 365 Outlook | Connected to the failure output of 1, 2, 4 and 5. Subject: `pl_rideshare_monthly failed`, body with `@pipeline().RunId` and the activity error |

### Why the Wait activity

dbt runs on the Warehouse and reads the bronze table through the lakehouse **SQL analytics endpoint**. The endpoint
picks up new Delta data in the background, usually within seconds. The short wait avoids a dbt run that reads the
table one moment before the new month appears. If your loads are much bigger, raise it.

## Schedule

Monthly, on the 20th at 06:00. TLC publishes each month with about two months of delay, so the run picks up the new
file when it appears. If there is no new month, the Spark jobs skip the download and the load, and dbt only rebuilds
the latest month.

## Load a specific month again

Run the pipeline by hand with these command line arguments on the two Spark activities:

- `sjd_01_ingest`: `--months 2026-09 --force`
- `sjd_02_bronze`: `--months 2026-09`

`fct_trips` is incremental by month (`delete+insert` on `trip_month`), so the reload replaces that month and never
duplicates trips.

## How to test it

1. Run the pipeline once by hand: every activity ends in green.
2. Run it again: nothing is downloaded, nothing is loaded and the row counts stay the same.
3. To see the alert, pass `--months 1999-01` to `sjd_01_ingest` (that file does not exist), run the pipeline and then
   remove the argument.
