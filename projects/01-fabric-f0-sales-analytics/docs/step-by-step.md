# Step by step guide

Follow these steps in order to build the whole project. Each step ends with a check so you know it worked.

| Step | What you do | Time |
|---|---|---|
| 1 | Create the F0 capacity and the workspaces | 15 min |
| 2 | Generate the demo data | 2 min |
| 3 | Create the storage account and upload the files | 10 min |
| 4 | Create the lakehouse and the OneLake shortcut | 10 min |
| 5 | Load silver and gold with Spark SQL | 15 min |
| 6 | Add the data quality checks | 5 min |
| 7 | Build the Direct Lake semantic model | 15 min |
| 8 | Build the Power BI report | 20 min |
| 9 | Ask questions with Copilot | 10 min |
| 10 | Automate with a pipeline | 10 min |
| 11 | Connect GitHub and deploy to production | 20 min |
| 12 | Measure the cost and pause | 5 min |

---

## 1. Create the F0 capacity and the workspaces

Follow [f0-capacity-setup.md](f0-capacity-setup.md): create the capacity, set the spending guardrails, then
create `ws-sales-dev` and assign it to the F0 capacity.

**Check:** the workspace shows the F0 capacity in *Workspace settings > License info*.

## 2. Generate the demo data

The company is **Northpeak Outdoor Supply**, a fictional outdoor gear distributor that sells in the United States,
Canada and Mexico.

```bash
cd data-generator
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python generate_sales_data.py --until 2026-10
```

Start with data up to October 2026. November is added later to show the incremental load.

**Check:** the script prints the row count per table and a total under 2,000.

## 3. Create the storage account and upload the files

```bash
az login
cd infra
./deploy.sh rg-fabric-f0-sales <region-of-your-capacity> <unique-storage-name>
./upload_data.sh <unique-storage-name>
```

`main.bicep` creates an ADLS Gen2 account (hierarchical namespace on, no public access, no account keys), the
container `sales-raw` and gives your user the *Storage Blob Data Contributor* role.

**Check:** `upload_data.sh` lists `regions/`, `salespeople/`, `customers/`, `products/` and the monthly files in `sales/`.

## 4. Create the lakehouse and the OneLake shortcut

1. In `ws-sales-dev`, create a lakehouse named `lh_sales`.
2. In the explorer, right click **Files** and choose **New shortcut**.
3. Select **Azure Data Lake Storage Gen2**.
4. URL: `https://<unique-storage-name>.dfs.core.windows.net`. Authentication: **Organizational account**
   (your user, which already has the data role).
5. Browse to the container `sales-raw`, select it and name the shortcut `sales_raw`.

**Check:** `Files/sales_raw` shows the five folders. Nothing was copied: the files are still only in Azure.

## 5. Load silver and gold with Spark SQL

The ETL runs as three Spark Job Definitions. For each file in `fabric/spark-jobs`:

1. In `ws-sales-dev`, select **New item > Spark Job Definition** and name it like the file (`sjd_01_silver`, ...).
2. Language **PySpark (Python)**. Upload the file as the **main definition file**.
3. Under **Lakehouse reference**, add `lh_sales` as the default lakehouse.
4. Select **Run** and follow it in **Monitor**.

Run them in order:

1. `sjd_01_silver` cleans the reference tables and loads `silver_sales` with `MERGE`.
2. `sjd_02_gold` builds the star schema: `gold_dim_date`, `gold_dim_customer`, `gold_dim_product`,
   `gold_dim_salesperson` and `gold_fact_sales`.

**Check:** the log of `sjd_01_silver` lists one row per monthly file, January 2025 to October 2026, and ends with
`silver_sales: 1616 order lines`.

### Incremental load

Generate the full data set (adds November 2026), upload again and rerun `sjd_01_silver`:

```bash
python generate_sales_data.py
../infra/upload_data.sh <unique-storage-name>
```

**Check:** `silver_sales` now has 1,692 rows. Run the job once more: it is still 1,692, nothing is duplicated.

## 6. Add the data quality checks

Run `sjd_03_quality`. It runs seven checks (row counts, duplicates, orphan keys, negative quantities, missing keys)
and appends the results to `audit_quality_log`. If any check fails, the job ends with an error.

**Check:** the output says `All 7 checks passed`.

## 7. Build the Direct Lake semantic model

1. In `lh_sales`, select **New semantic model**, name it `sm_sales` and select the five gold tables.
2. Create the relationships and settings in [model.md](../fabric/semantic-model/model.md).
3. Add the measures from [measures.dax](../fabric/semantic-model/measures.dax).
4. Add the role *Regional Manager* for row level security.

**Check:** with the demo data, `Net Sales` is **563,987.19**, `Margin %` is **45.4%** and `Orders` is **1,003**.

## 8. Build the Power BI report

Create a report from `sm_sales` in the same workspace and follow [report.md](report.md).

**Check:** the slicers filter every visual and the top region is Central.

## 9. Ask questions with Copilot

Follow the Copilot section in [report.md](report.md): ask Copilot in the report for a summary page and create a
Fabric data agent over the gold tables to answer questions in plain language.

**Check:** the data agent answers "What were net sales by region in 2026?" with the same numbers as the report.

## 10. Automate with a pipeline

Create `pl_sales_daily` as described in [pipeline.md](../fabric/pipeline/pipeline.md): the three Spark jobs, the
semantic model refresh, a failure alert and a daily schedule.

**Check:** a manual run ends with every activity in green.

## 11. Connect GitHub and deploy to production

Follow [cicd.md](cicd.md): connect `ws-sales-dev` to this repository, commit the workspace items and use a
deployment pipeline to promote them to `ws-sales-prod`.

**Check:** the items appear in the repository folder and in the production workspace.

## 12. Measure the cost and pause

Follow [cost-control.md](cost-control.md): check the Capacity Metrics app and Cost Management, write down the real
cost, then pause the F0 capacity.
