# Decisions and trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| Clean the files **before** they reach Fabric | Sources sent full extracts of 10 to 20 GB per table each week; most columns were never used. Cutting them at the edge lowers OneLake storage, pipeline copy time and SQL work | One more component (Python) to maintain outside Fabric |
| Same folder tree in SharePoint and in the Lakehouse | Anyone can trace a number back to its file; the pipeline needs no mapping table for paths | Renaming a SharePoint folder requires the same change in `etl.SourceConfig` |
| **Azure SQL engine** (Fabric SQL database) for the ETL | Client requirement: other applications connect to it. Full T-SQL: `MERGE`, encrypted procedures, transactions, `THROW` | Less elastic than Spark for very large reprocessing; solved by loading only what changed |
| ETL 100% in T-SQL | The client's team knows SQL; procedures are easy to review, version and encrypt | Business logic lives in the database instead of notebooks |
| `stg → tmp → pre` with the same structure in tmp and pre | One procedure shape for every table; a failure in tmp never touches presentation | Three copies of each table during the run (stg and tmp are emptied after) |
| `MERGE` on a row hash | Only rows that really changed are written, which keeps the F2 capacity comfortable | The hash must include every column that matters |
| Metadata driven pipelines (`etl.SourceConfig`) | New sources without editing pipelines; load order in one place | The configuration table becomes critical and is versioned with the code |
| Retries with `Until` and owner emails per source | Transient copy errors fix themselves; real errors reach the right person | More emails during incidents, mitigated by `NotifyTo` per source |
| Delete processed files only after presentation loads | Nothing is lost on failure; the next run starts from the same files | Storage holds a week of files until the run succeeds |
| Warehouse for the star schema | Clear separation between ETL work and reporting; cross database query from the SQL database | One more item to secure and monitor |
| Separate DEV and PROD workspaces | Development and tests never touch what the sales team uses; UAT runs in production before go live | Deployment step between workspaces for every change |
| F2 capacity | The data reduction and incremental loads keep the weekly run within its limits | Large backfills are scheduled outside business hours |
