"""Spark Job Definition 03 - Data quality checks.

Runs after every load. Each check writes one row to audit_quality_log.
If any check fails, the job ends with an error, the pipeline stops and the failure alert goes out.
"""
import uuid

from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("sjd_03_quality").getOrCreate()

spark.sql("""
CREATE TABLE IF NOT EXISTS audit_quality_log (
    run_id      STRING,
    check_name  STRING,
    table_name  STRING,
    bad_rows    BIGINT,
    passed      BOOLEAN,
    checked_at  TIMESTAMP
) USING DELTA
""")

run_id = str(uuid.uuid4())

checks = {
    "fact rows match silver": ("gold_fact_sales",
        "SELECT ABS((SELECT COUNT(*) FROM silver_sales) - (SELECT COUNT(*) FROM gold_fact_sales))"),
    "no duplicate order lines": ("gold_fact_sales",
        "SELECT COUNT(*) - COUNT(DISTINCT order_line_id) FROM gold_fact_sales"),
    "every sale has a customer": ("gold_fact_sales",
        "SELECT COUNT(*) FROM gold_fact_sales f LEFT ANTI JOIN gold_dim_customer c ON c.customer_id = f.customer_id"),
    "every sale has a product": ("gold_fact_sales",
        "SELECT COUNT(*) FROM gold_fact_sales f LEFT ANTI JOIN gold_dim_product p ON p.product_id = f.product_id"),
    "every sale has a date": ("gold_fact_sales",
        "SELECT COUNT(*) FROM gold_fact_sales f LEFT ANTI JOIN gold_dim_date d ON d.date_key = f.date_key"),
    "no negative quantities": ("silver_sales",
        "SELECT COUNT(*) FROM silver_sales WHERE quantity <= 0"),
    "no missing keys in sales": ("silver_sales",
        "SELECT COUNT(*) FROM silver_sales WHERE customer_id IS NULL OR product_id IS NULL OR order_date IS NULL"),
}

results = []
for name, (table, query) in checks.items():
    bad = spark.sql(query).collect()[0][0]
    results.append((run_id, name, table, int(bad), bad == 0))

schema = "run_id string, check_name string, table_name string, bad_rows bigint, passed boolean"
spark.createDataFrame(results, schema) \
    .selectExpr("*", "current_timestamp() AS checked_at") \
    .write.format("delta").mode("append").saveAsTable("audit_quality_log")

spark.createDataFrame(results, schema).show(truncate=False)

failed = [r for r in results if not r[4]]
if failed:
    raise Exception("Data quality failed: " + ", ".join(f"{r[1]} ({r[3]} rows)" for r in failed))
print(f"All {len(results)} checks passed. Run {run_id}")
