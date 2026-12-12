# Pipeline: pl_sales_daily

Runs the whole flow every morning and stops at the first error.

```
nb_01_silver  ->  nb_02_gold  ->  nb_03_quality  ->  Refresh sm_sales
      |               |                |                   |
      +---------------+----------------+-------------------+--> on failure: email alert
```

## Activities

| # | Activity | Type | Settings |
|---|---|---|---|
| 1 | Load silver | Notebook | `nb_01_silver`, default lakehouse `lh_sales` |
| 2 | Build gold | Notebook | `nb_02_gold`, runs on success of 1 |
| 3 | Quality checks | Notebook | `nb_03_quality`, runs on success of 2 |
| 4 | Refresh model | Semantic model refresh | `sm_sales`, runs on success of 3 |
| 5 | Failure alert | Office 365 Outlook | Connected to the failure output of 1, 2, 3 and 4. Subject: `pl_sales_daily failed`, body with `@pipeline().RunId` and the activity error |

## Schedule

Daily at 06:00 (your time zone). On F0 each run only consumes capacity units while it runs, so a daily schedule
costs a few minutes of compute per day.

## Session tip

The three notebooks run one after the other. Keep the Spark pool small (see `docs/f0-capacity-setup.md`) so each
session uses the minimum number of capacity units.

## How to test it

1. Run the pipeline once by hand: every activity should end in green.
2. Upload a new monthly file to the raw container (`sales/sales_2026_12.parquet`) and run it again:
   `silver_sales` grows, nothing is duplicated, and the report shows the new month after the refresh.
3. To see the alert, add a temporary cell with `assert False` at the end of `nb_03_quality`, run the pipeline, then remove it.
