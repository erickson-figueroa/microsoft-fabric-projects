# Architecture

![Architecture](../images/architecture.png)

## The flow, step by step

1. **Nine source systems deliver files every week.** The operator's ERP and its commission system, prepaid recharges,
   SIM cards received, the list of points of sale, equipment sales and costs, promoters, and the internal system that
   records every SIM activation in the field. They arrive as CSV and TXT, some tables between 10 and 20 GB per week.
2. **SharePoint is the landing zone.** Each source drops into its own folder (see
   `../images/screenshots/sharepoint-source-folders.png`). Before this project, people downloaded these files by hand,
   made backups, deleted old ones and watched every weekly run. The site eventually ran out of space.
3. **Power Automate and Python take over that work.** A flow detects new files, keeps a dated backup and deletes
   backups older than 30 days. It then starts a Python job that removes columns the reports never use, drops duplicate
   and empty rows, parses the activation event files and uploads the result to OneLake. Details in
   `../power-automate/README.md` and `../python/`.
4. **The Lakehouse keeps the same folder tree as SharePoint.** `dev_lakehouse/Files` mirrors the source folders one to
   one (see `../images/screenshots/fabric-lakehouse-folders.jpg`), so anyone can trace a number back to the file it came
   from.
5. **`pl_IngestFilesToStaging` copies each folder into the SQL database.** It is metadata driven: the list of sources,
   their staging tables and procedures live in `etl.SourceConfig`.
6. **The SQL database runs the whole ETL in T-SQL.** The client asked for an Azure SQL database because other
   applications connect to it. Inside Fabric this is the SQL database item (`ETL_DB`), which runs on the Azure SQL
   engine. Every table follows the same pattern, `stg → tmp → pre`, with encrypted procedures and a run log.
7. **`pl_IngestDataToPresentation` runs the procedures in order,** sends an email when a step fails and a summary when
   the run ends, deletes the processed files and loads the Warehouse.
8. **The Warehouse holds the star schema** (`dwh_project`): 22 dimensions and 4 fact tables.
9. **Two semantic models and one Power BI report** serve the sales department: points of sale, map, equipment,
   promoters, commissions, alerts and top 100 lists.

## Fabric items in the DEV workspace

![Workspace](../images/screenshots/fabric-workspace-dev.jpg)

| Item | Type | Role |
|---|---|---|
| `dev_lakehouse` | Lakehouse | Landing area for the pre-cleaned files, same folders as SharePoint |
| `ETL_DB` | SQL database | ETL in T-SQL: `stg`, `tmp`, `pre` and `etl` schemas |
| `dwh_project` | Warehouse | Star schema for reporting |
| `sm_PuntoVenta`, `sm_ComisionesCuentas` | Semantic models | Measures, relationships and alerts |
| `CONFIDENCIAL v1.0.1` | Report | The Power BI report used by the sales department |
| `CONFIDENCIAL_Data_Pipelines` | Folder | The four pipelines and the source code notebook |

## Capacity

The whole platform runs on an **F2** capacity. Two choices made that possible: the heavy reduction of data before it
reaches Fabric (step 3), and loading only what changed each week (`MERGE` on hashes in `sp_Prod`) instead of rebuilding
tables. See `decisions.md`.

## From sketch to design

The design started on paper. These are the original drawings:

| First idea | Load pattern per table | Final design |
|---|---|---|
| ![](../images/sketches/first-architecture-sketch.png) | ![](../images/sketches/pipeline-pattern-sketch.png) | ![](../images/sketches/final-architecture-sketch.png) |

The load pattern, redrawn:

![Pipeline pattern](../images/pipeline-pattern.png)
