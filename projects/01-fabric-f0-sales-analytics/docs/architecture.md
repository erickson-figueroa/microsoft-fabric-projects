# Architecture

![Architecture](../images/architecture.png)

## Data flow

1. **Source.** The data generator writes monthly sales files and reference tables as Parquet.
2. **Raw storage.** The files are uploaded to the `sales-raw` container in an ADLS Gen2 account in Azure.
3. **OneLake shortcut.** The lakehouse `lh_sales` exposes the container as `Files/sales_raw`. Fabric reads the files
   in place; nothing is copied.
4. **Silver.** `sjd_01_silver` cleans and types the data with Spark SQL and loads sales incrementally with `MERGE`.
5. **Gold.** `sjd_02_gold` builds the star schema: one fact table and four dimensions.
6. **Quality.** `sjd_03_quality` runs seven checks and logs them; a failure stops the flow.
7. **Semantic model.** `sm_sales` reads the gold tables in Direct Lake mode.
8. **Consumption.** The Power BI report, Copilot and a Fabric data agent answer business questions.
9. **Orchestration.** `pl_sales_daily` runs steps 4 to 7 every morning and alerts on failure.
10. **Lifecycle.** `ws-sales-dev` is synced with GitHub; a deployment pipeline promotes items to `ws-sales-prod`.

## Components

| Layer | Component | Name |
|---|---|---|
| Capacity | Fabric F0, on demand billing | `fabricf0sales` |
| Raw storage | ADLS Gen2 account and container | `<unique-storage-name>` / `sales-raw` |
| Lakehouse | Lakehouse with a OneLake shortcut | `lh_sales` / `Files/sales_raw` |
| Transformation | Spark Job Definitions with Spark SQL | `sjd_01_silver`, `sjd_02_gold`, `sjd_03_quality` |
| Model | Direct Lake semantic model | `sm_sales` |
| Reporting | Power BI report | Northpeak Sales Overview |
| AI | Copilot in Power BI and a Fabric data agent | `da_sales` |
| Orchestration | Data pipeline | `pl_sales_daily` |
| Lifecycle | Git integration and deployment pipeline | GitHub, `dp_sales` |

## Medallion layers

| Layer | Where | Tables |
|---|---|---|
| Raw | ADLS Gen2, read through the shortcut | Parquet: `regions`, `salespeople`, `customers`, `products`, `sales/sales_YYYY_MM` |
| Silver | `lh_sales` | `silver_regions`, `silver_salespeople`, `silver_customers`, `silver_products`, `silver_sales` |
| Gold | `lh_sales` | `gold_dim_date`, `gold_dim_customer`, `gold_dim_product`, `gold_dim_salesperson`, `gold_fact_sales` |
| Audit | `lh_sales` | `audit_quality_log` |

## Data model

```
                    gold_dim_date
                         |
gold_dim_customer --- gold_fact_sales --- gold_dim_product
                         |
                 gold_dim_salesperson
```

Details in [model.md](../fabric/semantic-model/model.md).

## Security

- The storage account has no public access and does not accept account keys: only Microsoft Entra ID identities
  with a data role can read it.
- The shortcut uses an organizational account that has *Storage Blob Data Contributor* on the account.
- Row level security in the semantic model limits each regional manager to their region.
- No secrets are stored in the Spark jobs or in this repository.
