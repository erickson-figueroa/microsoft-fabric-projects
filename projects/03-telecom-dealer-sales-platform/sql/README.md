# T-SQL

Reference version of the ETL framework that runs in the Fabric SQL database (Azure SQL engine). The production
procedures are encrypted (`WITH ENCRYPTION`) and hold the client's business rules, so they are not published. What is
here is the same framework and the same load pattern, written against a placeholder table called `Example` with generic
columns. Every real table followed this pattern.

| File | What it does |
|---|---|
| `00_schemas.sql` | Schemas: `stg` (raw copy), `tmp` (clean), `pre` (presentation), `etl` (control) |
| `01_etl_framework.sql` | Source metadata, run log and the procedures the pipelines call to start and close a run |
| `02_pattern_sp_temp.sql` | `stg → tmp`: types, trims, rejects and removes duplicates |
| `03_pattern_sp_prod.sql` | `tmp → pre`: `MERGE` with counts of rows inserted and updated |
| `04_sp_delete.sql` | Empties `stg` and `tmp` for a source once presentation is loaded |
| `05_pos_locations.sql` | Points of sale on the map: latest valid coordinates per point of sale from the activation events |
| `06_warehouse_load.sql` | Loads the star schema in the Warehouse from `pre`, with a cross database query |
| `07_monitoring_queries.sql` | Queries used to check runs, failures and volumes |

Run them in order on an empty database to get a working copy of the framework.
