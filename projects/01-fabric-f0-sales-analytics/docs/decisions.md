# Architecture decisions

Each decision records the context, what was chosen and what it costs us. Short on purpose.

## 1. F0 capacity instead of a reserved size

**Context.** A small company wants the full Fabric stack but cannot justify a capacity running all month.
**Decision.** Use F0 with on demand billing, spending limits per category and a low Spark maximum.
**Trade-off.** F0 is in preview and the spending limit is a guardrail, not a hard stop. For steady heavy workloads a
reserved size is cheaper per CU hour. F0 fits development, demos and light production loads.

## 2. Raw files in ADLS Gen2, read through a OneLake shortcut

**Context.** Raw monthly files are history: written once, read rarely.
**Decision.** Keep them in our own ADLS Gen2 account and read them with a shortcut. Only silver and gold live in OneLake.
**Trade-off.** One more Azure resource to manage and secure. In exchange the raw data is not stored twice, we control
its tier and retention, and it stays available even if the capacity is paused for months.

## 3. One lakehouse and Spark SQL, no warehouse

**Context.** The transformations are joins, casts and aggregations on small tables.
**Decision.** Do everything in one lakehouse with Spark SQL notebooks.
**Trade-off.** Spark sessions take a little time to start and consume capacity units while they run. A warehouse
would add T-SQL write support, but also a second item to secure and deploy. One engine keeps the project simple.

## 4. Incremental silver, full rebuild of gold

**Context.** Sales arrive as monthly files. Reference tables are tiny.
**Decision.** `MERGE` into `silver_sales` on `order_line_id`; rebuild every gold table from silver on each run.
**Trade-off.** A full gold rebuild would be slow on large volumes. Here it takes seconds and removes a whole class of
bugs. When the fact table grows into millions of rows, switch gold to `MERGE` too.

## 5. Direct Lake semantic model

**Context.** The report must be fast without paying for a full copy of the data on every refresh.
**Decision.** Direct Lake on the gold tables.
**Trade-off.** Direct Lake reads physical Delta tables, so business logic belongs in gold, not in SQL views.
That is the right place for it anyway.

## 6. Quality checks that stop the pipeline

**Context.** A wrong number in front of the business costs more than a late number.
**Decision.** Seven checks after every load, logged to `audit_quality_log`; any failure stops the pipeline before the
model refresh and sends an alert.
**Trade-off.** A bad file delays the report until someone fixes it. That is intentional.

## 7. Git integration plus deployment pipeline

**Context.** Changes must be reviewable and production must never be edited by hand.
**Decision.** Development workspace synced with GitHub, promotion to production with a Fabric deployment pipeline.
**Trade-off.** Two workspaces to maintain. Worth it from the first change that would otherwise break production.

## 8. Generated demo data

**Context.** Portfolio projects must never expose real customer data.
**Decision.** A seeded Python generator builds the data, so anyone gets the same files and the same results.
**Trade-off.** Synthetic data is cleaner than real data. The quality checks are there for the day it is not.
