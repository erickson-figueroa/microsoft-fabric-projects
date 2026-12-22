# Cost control

## Where the capacity goes

| Workload | When it runs | How to keep it low |
|---|---|---|
| `sjd_01_ingest` | Once a month | It only downloads a month that is not there yet |
| `sjd_02_bronze` | Once a month | It only loads new months; each month replaces its own partition |
| dbt job on the warehouse | Once a month, plus your test runs | `fct_trips` is incremental: only the latest and new months are rebuilt |
| Direct Lake model | When people open the report | Most visuals read `fct_trips_hourly`, 57 times smaller than the trip table |
| Pull request checks | On every change | They run on GitHub with DuckDB: zero Fabric capacity |

The pull request checks are the main saving of this design: development and review do not touch the capacity.

## Storage

Each month adds about 500 MB of raw Parquet and a similar amount in the bronze and warehouse tables. If you only
need recent history, delete old raw files once they are in bronze, and old months from the facts with a small dbt
`run-operation` or a `DELETE` by `trip_month`.

## Budget with email alerts

In the Azure portal, create a monthly budget on the subscription that holds the capacity, with alerts at 50%, 80% and
100%. It does not stop anything, but you know before the bill does.

## How to measure the real cost

1. Install the **Microsoft Fabric Capacity Metrics** app.
2. Filter by the workspace and look at the CU seconds of each item after one full monthly run.
3. Multiply the CU hours by your capacity's price. On pay as you go, check the current price for your region on the
   [Microsoft Fabric pricing page](https://azure.microsoft.com/pricing/details/microsoft-fabric/).

## If you use a small capacity

Two months of data is about 41 million trips. That fits a trial or an F2 capacity for a monthly batch. If you work on
a pay as you go capacity, pause it when you finish and run the dbt project on your machine with DuckDB while you
develop.

## Checklist when you finish

- [ ] Pipeline schedule off, or set to monthly.
- [ ] Capacity paused if you are not using it.
- [ ] Raw files older than the history you need deleted.
- [ ] GitHub token for the dbt job with an expiry date.
