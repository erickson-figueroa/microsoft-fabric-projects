# What the factory leaves in Microsoft Fabric

[Versión en español](despliegue-fabric.md)

Everything below was created by `desplegar.py` from code, with no clicks in the portal. The screenshots are from the
real workspace of the Altamar rehearsal, taken on 29 Dec 2026 after the full deployment.

The rule behind the design: heavy work happens in the local workshop (Spark in Docker, dbt on SQL Server, Polars), and
Fabric receives code that already passed every test. Fabric is the destination, not the lab.

## 1. Workspace

![Workspace](../images/fabric/01_workspace.png)

One workspace per client and environment: `ws-altamar-dev`. It holds 6 items and nothing else:

| Item | Type | What it does |
|---|---|---|
| `lh_altamar` | Lakehouse | Landing files and bronze Delta tables |
| `lh_altamar` | SQL analytics endpoint | Read-only T-SQL over the bronze tables, created by Fabric with the Lakehouse |
| `sjd_01_bronze` | Spark Job Definition | Loads landing into bronze |
| `wh_altamar` | Warehouse | Silver, gold and audit, built by dbt |
| `sm_altamar` | Semantic model | Direct Lake model over the gold tables |
| `rpt_altamar` | Report | The Power BI report for the client |

No notebooks: every transformation is a versioned file (`.py` or `.sql`) that ran locally first.

## 2. Lineage

![Lineage](../images/fabric/02_lineage.png)

Fabric draws the dependencies on its own. Two paths are visible:

- **Lakehouse → SQL endpoint and Spark job.** The job writes into the Lakehouse; dbt reads bronze through the endpoint.
- **Warehouse → semantic model → report.** The model reads only gold tables, and the report reads only the model.

## 3. Lakehouse: bronze tables

![Lakehouse bronze tables](../images/fabric/03_lakehouse_bronze_tables.png)

9 Delta tables, one per source table, with the same columns as the source plus 2 audit columns (`source_file`,
`ingested_at`). Bronze keeps the data as it arrived: duplicates and bad rates stay here so they can be traced later.

The job casts `timestamp_ntz` columns to `timestamp` before writing. Without that, the SQL endpoint hides those
columns and dbt fails with "invalid column".

## 4. Lakehouse: landing files

![Lakehouse landing files](../images/fabric/04_lakehouse_landing_files.png)

`Files/landing` keeps the raw files in 3 folders, one per source: `erp` (Parquet exported from SQL Server),
`inventario` (CSV from the warehouses) and `tipo_cambio` (the USD to CAD rates, in JSON). The deploy uploads them through the
OneLake API, so the same files the local workshop used are the ones Fabric processes.

## 5. Monitor: the runs

![Monitor hub](../images/fabric/05_monitor_runs.png)

The Monitor hub shows every run with its status and time. Here: 2 runs of `sjd_01_bronze` (the second one after the
`timestamp_ntz` fix, 112 seconds) and the refresh of `sm_altamar`. The deploy script waits for each run to finish and
stops if one fails.

## 6. Warehouse: the dbt schemas

![Warehouse schemas](../images/fabric/06_warehouse_schemas.png)

dbt creates 4 schemas, one per layer:

| Schema | Materialized as | Content |
|---|---|---|
| `staging` | views | One clean view per source: names, types, duplicates removed |
| `intermediate` | views | Business rules: validated lines, daily exchange rate, calendar |
| `marts` | tables | The star schema for Power BI: 4 dimensions and 3 facts |
| `audit` | table | Data quality results the client can read |

`dbo`, `INFORMATION_SCHEMA`, `queryinsights` and `sys` come with every Fabric Warehouse.

The Warehouse is case sensitive (collation `Latin1_General_100_BIN2_UTF8`). The local SQL Server database uses the same
collation, so a wrong case fails in the workshop and never in Fabric.

## 7. Warehouse: a gold table

![fct_ventas](../images/fabric/07_warehouse_fct_ventas.png)

`marts.fct_ventas`: 29,120 sales lines, 13 columns, amounts in the original currency and in CAD. The 60 dbt tests ran
here with the same result as locally: 60 of 60.

## 8. Semantic model

![Semantic model](../images/fabric/08_semantic_model.png)

`sm_altamar` is written in TMDL by `generar_tmdl.py` and published with fabric-cicd. Direct Lake mode, so the report
reads the Delta files of the Warehouse without importing a copy. 7 tables, 8 relationships and 11 DAX measures. After
the refresh, 9 key measures were queried through the Power BI API and all 9 matched the local numbers.

## 9. Report

![Report](../images/fabric/09_report.png)

`rpt_altamar` is also code: `generar_reporte.py` writes the report definition (3 pages, 23 visuals, the OneCore Data
theme) and the deploy binds it to the model and publishes it. The same step exports a PDF to check the numbers.

## How it is deployed

One script deploys everything in order (workspace, Lakehouse, files, Spark job, dbt, semantic model and report)
through the Fabric REST API, OneLake and fabric-cicd. Each step can run on its own and be repeated: if an item
already exists, it is reused. The source code is private.
