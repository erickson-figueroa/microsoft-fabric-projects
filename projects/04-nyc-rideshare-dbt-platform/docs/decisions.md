# Architecture decisions

Each decision records the context, what was chosen and what it costs us. Short on purpose.

## 1. Real data from NYC TLC

**Context.** A dbt project only proves something if the data is real: volume, messy rows and business rules that
matter.
**Decision.** Use the High Volume For-Hire Vehicle trip records that the NYC Taxi & Limousine Commission publishes
every month: every Uber and Lyft trip in New York, about 20 million a month, with fare, driver pay and tips.
**Trade-off.** Data arrives about two months late and TLC sometimes republishes a file. The pipeline is built for
both: it looks for the newest month and the fact table replaces a month instead of appending it.

## 2. Spark for loading, dbt with T-SQL for transforming

**Context.** Downloading files and writing Delta is engineering work. Turning trips into business tables is logic
that analysts need to read and review.
**Decision.** Python and PySpark in two Spark Job Definitions until bronze. Everything after that is T-SQL in dbt on
a Fabric Warehouse.
**Trade-off.** Two engines instead of one. In exchange each one does what it does best, and the business logic is in
the language most data teams already know.

## 3. Warehouse with dbt-fabric instead of Lakehouse with dbt-fabricspark

**Context.** The Fabric dbt job supports both adapters.
**Decision.** The Warehouse with `dbt-fabric`.
**Trade-off.** The Warehouse is one more item. It gives full T-SQL, fast SQL starts without a Spark session, and
`delete+insert` incremental models that are easy to reason about.

## 4. The Fabric dbt job, published from a branch

**Context.** The dbt job needs `dbt_project.yml` at the root of the repository branch it reads. This repository holds
many projects.
**Decision.** A GitHub workflow publishes the `dbt` folder to its own branch after the tests pass.
**Trade-off.** One more branch to know about. In exchange the project stays with the others, and Fabric only ever runs
code that passed the tests.

## 5. Pull request checks on DuckDB

**Context.** Running dbt against Fabric from GitHub needs a service principal, secrets and capacity on every pull
request.
**Decision.** The models are written to run on both engines, and the pull request check runs them on DuckDB with
6,000 real trips.
**Trade-off.** A difference between engines could slip through. It is kept small: no packages, dbt's cross-database
macros and four documented macros of our own. The real build in Fabric runs the same 33 tests.

## 6. Keep every trip, flag the rejected ones

**Context.** Silently dropping bad rows hides problems in the source.
**Decision.** `int_trips__validated` keeps every trip with its `reject_reason`, the audit table counts them, and a
test stops the run if fewer than 95% are valid.
**Trade-off.** One more model. In exchange anyone can see what was rejected and why, month by month.

## 7. Trips outside New York are valid

**Context.** About 1 million trips a month end in zone 265, "Outside of NYC". A first version of the rules rejected
them as unknown zones.
**Decision.** Only zone 264, "Unknown", is rejected.
**Trade-off.** None for the analysis: those trips have fares and driver pay like any other. The rule change took the
valid share from 95.2% to 99.9%.

## 8. Incremental fact by month

**Context.** Rebuilding 40 million trips every month costs capacity for nothing.
**Decision.** `fct_trips` is incremental with `delete+insert` on `trip_month`: each run rebuilds only the latest
month it has and adds new ones.
**Trade-off.** A change to a business rule needs `dbt build --full-refresh` once to apply it to old months.

## 9. An hourly summary for the report

**Context.** Most questions are about companies, zones, days and hours, not single trips.
**Decision.** `fct_trips_hourly` sums the trips by day, hour, pickup zone and company: 57 times fewer rows.
**Trade-off.** Single-trip analysis needs `fct_trips`. It stays available in the model for drill through.
