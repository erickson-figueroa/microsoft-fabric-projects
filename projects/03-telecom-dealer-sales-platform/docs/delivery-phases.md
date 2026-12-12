# Delivery phases

Freelance engagement, delivered in 2025. The phases follow the work plan agreed with the client; the dates come from
the project artifacts.

| Phase | Workspace | When | Main tasks |
|---|---|---|---|
| 1. Ingestion and initial storage | DEV | February to April 2025 | Folder structure in OneLake by data source, manual for users on how files are delivered, data validation with notification of inconsistencies, pipelines that load the raw files into staging, validation of the raw load |
| 2. Transformation and modeling | DEV | April to May 2025 | Dimensional design (facts and dimensions), transformation pipelines from staging to the presentation layer, data quality checks, performance tuning with indexes and partitions |
| 3. Semantic model and reports | DEV | April to June 2025 | Semantic model on top of the presentation layer, DAX measures, validation of measures and relationships, report and dashboard design, functional and performance tests |
| 4. Production deployment | PROD | June 2025 | New production workspace, deployment of Lakehouse files, warehouse tables, pipelines, semantic models and reports, user acceptance tests, automatic refresh of Lakehouse, warehouse and reports. Report version 1.0.1 published on June 30, 2025 |
| 5. Maintenance and monitoring | PROD | After go live | Performance monitoring, technical documentation and user manual, maintenance plan for updates and new sources |

## Layers defined in the plan

| Layer | Where | Content |
|---|---|---|
| Landing | OneLake / Lakehouse Files | CSV, Excel and TXT files as delivered, one folder per source |
| Staging (`stg`) | SQL | One table per file, same name as the file, raw values |
| Presentation (`pre`) | SQL / Warehouse | Clean dimensions and fact tables, the only layer the reports read |
| Reporting | Power BI | Semantic models connected to presentation, reports and dashboards |

Two pipelines carry the data between layers: one for ingestion (landing to staging, with Copy activities) and one for
transformation (staging to presentation, with stored procedures for cleaning, typing and building the dimensional
model).

## How the design evolved

The plan placed staging and presentation inside the warehouse. During phase 2 the ETL moved to the SQL database
(Azure SQL engine) to get full T-SQL control: `MERGE`, transactions, encrypted procedures and temporary `tmp` tables
dropped after each run, plus the client's requirement that other applications could connect to it. The warehouse kept
the star schema for reporting. The sketches in `architecture.md` show that path, from the first idea to the final design.
