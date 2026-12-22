# 04. Ride-hailing marketplace analytics with dbt on Microsoft Fabric

[Leer en español](README.es.md)

Every Uber and Lyft trip in New York City, about 20 million a month, loaded with Spark, modeled and tested with
**dbt** on a Fabric Warehouse, and served to Power BI in Direct Lake. Spark Job Definitions in Python, T-SQL in dbt,
33 data tests, an incremental fact table, a monthly pipeline and CI/CD with GitHub Actions.

![Architecture](images/architecture.png)

## The business problem

A mobility analytics team needs one trusted answer to questions that move money: how the market splits between Uber
and Lyft, how much of each fare goes to the driver and how much the platform keeps, where riders wait the longest
and at what time demand peaks.

The data is real and public: the NYC Taxi & Limousine Commission publishes every high volume for-hire trip each
month. It is also big and messy, with about 20 million rows a month, files that arrive two months late and are
sometimes republished, trips with no fare, meters that recorded zero miles and requests logged after the pickup.

The question this project answers: **how do you turn a raw monthly file of 20 million trips into tested, documented
business tables that a team can trust and change safely?**

## What was built

| Layer | What it does | Where |
|---|---|---|
| Ingestion | Spark Job Definition in Python. Downloads only the months that are not in the lakehouse yet | [sjd_01_ingest](fabric/spark-jobs/sjd_01_ingest.py) |
| Bronze | Spark Job Definition in PySpark. Delta table partitioned by month; a month is replaced, never appended twice | [sjd_02_bronze](fabric/spark-jobs/sjd_02_bronze.py) |
| Silver | dbt staging and intermediate models in T-SQL: names, types, nine data quality rules, business measures | [dbt/models](dbt/models/) |
| Gold | dbt marts: incremental trip fact, hourly summary, date, zone and company dimensions | [dbt/models/marts](dbt/models/marts/) |
| Data quality | 33 tests on every build, an audit table with every rejected trip and its reason | [dbt-project.md](docs/dbt-project.md#tests) |
| Semantic model | Direct Lake on the warehouse, DAX measures for market share, driver share, take rate and wait time | [semantic-model](fabric/semantic-model/) |
| Report | Market, driver economics, service and data quality pages, plus Copilot | [report.md](docs/report.md) |
| Orchestration | Monthly pipeline: Spark jobs, dbt job, model refresh and email on failure | [pipeline.md](fabric/pipeline/pipeline.md) |
| CI/CD | Every pull request runs the whole dbt project on DuckDB with 6,000 real trips; the tested code is published for the Fabric dbt job; deployment pipeline dev to prod | [cicd.md](docs/cicd.md) |

## Results with the real data

August and September 2026, built with the same models and tests that run in Fabric:

| Metric | September 2026 |
|---|---|
| Trips in the TLC file | 20,987,681 |
| Trips that pass the quality rules | 20,967,144 (99.9%) |
| Market share | Uber 73.5%, Lyft 26.5% |
| Riders paid (fare, taxes, fees, tips) | $750.1 million |
| Drivers received | $465.2 million, 77.6% of the base fare |
| Platforms kept from the base fare (estimate) | $134.0 million, 22.4% |
| Platform take by company | Uber 21.8%, Lyft 24.2% |
| Riders who tip | Uber 17.6%, Lyft 22.8% |
| Peak hour | 18:00 |
| Busiest pickup zones | LaGuardia Airport, JFK Airport |
| Median wait for a car | Manhattan 4.3 min, Staten Island 5.5 min |

| Check | Result |
|---|---|
| dbt build | 44 nodes, 33 tests, all passing |
| Incremental load | Adding September keeps August at 20,487,846 trips and adds 20,967,144; a third run changes nothing |
| Trip table vs hourly table | 41,454,990 trips vs 728,655 rows, same totals |

## Key decisions

- **Spark to load, dbt with T-SQL to transform:** each engine does what it does best, and the business logic is in
  the language most data teams already know.
- **Warehouse with `dbt-fabric`:** full T-SQL and simple `delete+insert` incremental models.
- **Every trip kept with its reject reason:** problems in the source are visible, and a test stops the run if a file
  arrives broken.
- **Pull request checks on DuckDB:** the models run on both engines, so every change is tested without touching
  the capacity.
- **Hourly summary for the report:** 57 times fewer rows, so Direct Lake stays fast on a small capacity.

The full reasoning and the trade-offs are in [decisions.md](docs/decisions.md).

## Build it yourself

1. [Follow the step by step guide](docs/step-by-step.md)
2. [Understand the dbt project](docs/dbt-project.md)
3. [Review the architecture](docs/architecture.md)

Requirements: a Fabric capacity (a trial or F2 is enough), a Fabric enabled Microsoft Entra ID account, a GitHub
account and Python 3.10 or later.

## Repository layout

```
04-nyc-rideshare-dbt-platform/
├── dbt/
│   ├── models/          staging, intermediate, marts, audit
│   ├── seeds/           taxi_zones, hvfhs_companies
│   ├── macros/          cross-database helpers, custom tests, schema names
│   ├── tests/           singular tests
│   └── dbt_project.yml
├── fabric/
│   ├── spark-jobs/      sjd_01_ingest (Python), sjd_02_bronze (PySpark)
│   ├── semantic-model/  model.md, measures.dax
│   └── pipeline/        pipeline.md
├── ci/                  DuckDB profile, bronze builder and 6,000-trip sample for the pull request checks
├── docs/                step by step, dbt project, architecture, CI/CD, cost control, report, decisions
└── images/              architecture diagram
```

## Data source

[NYC Taxi & Limousine Commission, Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page),
High Volume For-Hire Vehicle trip records, published as open data by the City of New York. The records list trips by
taxi zone and carry no personal information about riders or drivers. Review the City's terms of use before using the
data in your own products.

## Video

The full build is on the OneCore Data YouTube channel:
[Microsoft Fabric Projects](https://www.youtube.com/playlist?list=PLN_xEmlF6Bbk) (English) and
[Proyectos de Microsoft Fabric](https://www.youtube.com/playlist?list=PLVFcgPUzk-WI) (Spanish).

---

Built by Erickson Figueroa, [OneCore Data](https://www.youtube.com/@onecoredata). Microsoft Fabric Architecture, AI-Ready.
