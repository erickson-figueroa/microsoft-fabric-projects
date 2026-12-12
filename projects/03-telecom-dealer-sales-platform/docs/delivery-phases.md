# Delivery phases

Freelance engagement, delivered in 2025. Dates come from the project artifacts.

| Phase | When | Delivered |
|---|---|---|
| 1. Discovery and dictionary | February 2025 | Interviews with sales, list of metrics and their business meaning (`metrics-dictionary.md`) |
| 2. Architecture | March to April 2025 | First sketch (March), load pattern per table (April), final design with full T-SQL control (end of April) |
| 3. Landing and automation | April 2025 | Lakehouse with the SharePoint folder tree, Power Automate flows, Python cleaning and upload |
| 4. ETL in T-SQL | April to May 2025 | `etl` framework, `stg → tmp → pre` procedures per source, pipelines with retries and emails |
| 5. Star schema and models | April to May 2025 | Warehouse, `sm_PuntoVenta`, `sm_ComisionesCuentas` (May 2025) |
| 6. Report and alerts | April to June 2025 | Report pages, map, alerts, top 100, user guide for the sales department |
| 7. Go live | June 2025 | Version 1.0.1 of the report published on June 30, 2025 |
| 8. Support | After go live | New sources added through `etl.SourceConfig`, historical backfills with `pl_IngestHistoricalData` |
