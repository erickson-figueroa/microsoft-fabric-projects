<p align="center"><img src="images/architecture.png" alt="Architecture" width="100%"></p>

# 03 · Sales, activations and commissions platform for a nationwide telecom dealer

**Real client project, delivered as a freelance engagement in 2025. Client name withheld.** [Leer en español](README.es.md)

The largest authorized dealer of the leading telecom operator in the Dominican Republic received weekly raw files from **9 systems**, including
the operator's ERP, in a SharePoint site. Some tables weighed **10 to 20 GB per week**. People downloaded them by hand,
kept backups, deleted old ones and watched every run, until the site ran out of space and the process could not be
managed anymore.

This project automated the whole process on **Microsoft Fabric**, from the moment a file lands in SharePoint to the
Power BI report the sales department uses to manage tens of thousands of points of sale.

## Results

- **100% automated** weekly process: arrival, backup, retention, cleaning, load, model refresh and notifications.
- **Close to 85% lower cost** than the previous process.
- Runs on an **F2** capacity.
- One version of the truth in an **Azure SQL** database that the reports and other applications share.
- Alerts on low stock, points of sale without sales or not healthy, and top and bottom 100 lists, so the team acts the
  same week the data arrives.

Full list in [docs/results.md](docs/results.md).

## Stack

Microsoft Fabric (Lakehouse, SQL database on the Azure SQL engine, Warehouse, Data Factory pipelines, semantic models)
· SharePoint · Power Automate · Python · T-SQL · Power BI

## How it works

| Step | What happens | Where |
|---|---|---|
| 1 | Nine systems drop CSV and TXT files in SharePoint, one folder per source | [docs/data-sources.md](docs/data-sources.md) |
| 2 | Power Automate detects them, keeps a dated backup and deletes backups older than 30 days | [power-automate/](power-automate/README.md) |
| 3 | Python removes unused columns, duplicates and empty rows, parses the activation event files and uploads to OneLake | [python/](python/) |
| 4 | The Lakehouse keeps the same folder tree as SharePoint | [docs/architecture.md](docs/architecture.md) |
| 5 | `pl_IngestFilesToStaging` copies every folder into staging, driven by `etl.SourceConfig` | [fabric/pipelines/](fabric/pipelines/README.md) |
| 6 | T-SQL procedures load `stg → tmp → pre` with `MERGE`, run log and encrypted business rules | [sql/](sql/README.md) |
| 7 | `pl_IngestDataToPresentation` runs them in order, emails failures and a summary, deletes processed files and loads the Warehouse | [fabric/pipelines/](fabric/pipelines/README.md) |
| 8 | Star schema with 22 dimensions and 4 fact tables, two semantic models | [fabric/semantic-model/](fabric/semantic-model/README.md) |
| 9 | Power BI report: points of sale, map, equipment, promoters, commissions, alerts | [docs/report-and-alerts.md](docs/report-and-alerts.md) |

![Load pattern](images/pipeline-pattern.png)

## The report

![Overview](images/screenshots/report-overview.jpg)

![Map](images/screenshots/report-map-status.jpg)

Every page and alert is described in [docs/report-and-alerts.md](docs/report-and-alerts.md), and every measure in
[docs/metrics-dictionary.md](docs/metrics-dictionary.md).

## Documentation

| Document | Content |
|---|---|
| [architecture.md](docs/architecture.md) | The flow, the Fabric items and the original sketches |
| [data-sources.md](docs/data-sources.md) | Sources, folders and lineage from source tables to the model |
| [metrics-dictionary.md](docs/metrics-dictionary.md) | Business meaning of every measure and status |
| [report-and-alerts.md](docs/report-and-alerts.md) | Report pages, map and alerts |
| [decisions.md](docs/decisions.md) | Decisions and trade-offs |
| [delivery-phases.md](docs/delivery-phases.md) | Project phases and timeline |
| [results.md](docs/results.md) | Before and after |
| [confidentiality.md](docs/confidentiality.md) | What is published and what is not |

## Confidentiality

Real client, confidential. The name and logo are replaced with **CONFIDENCIAL**. Only table names and relationships of
the data model are shown; columns, keys and calculation rules are not published because they contain business rules
that cannot be disclosed. The code in this folder is a reference version of the production framework, written with
placeholder tables. Details in [docs/confidentiality.md](docs/confidentiality.md).

## Repository layout

```
03-telecom-dealer-sales-platform/
├── docs/                   Architecture, sources, metrics, report, decisions, phases, results
├── images/                 Architecture, load pattern, sketches and sanitized screenshots
├── power-automate/         SharePoint flows: arrival, backup and retention
├── python/                 Pre-cleaning, activation events parser (with test), OneLake upload
├── sql/                    ETL framework and load pattern in T-SQL
└── fabric/
    ├── pipelines/          Pipeline design and trimmed export
    └── semantic-model/     Models, tables and modeling rules
```
