"""Spark Job Definition 01 - Silver: clean and load the raw files.

Reads the Parquet files that live in Azure Data Lake Storage Gen2 through the OneLake shortcut
Files/sales_raw and writes clean Delta tables in the default lakehouse (lh_sales).

* Reference tables (regions, salespeople, customers, products) are small, so they are rebuilt on every run.
* Sales are loaded incrementally with MERGE: running the job twice never duplicates a row.

Command line argument (optional): the raw folder. Default: Files/sales_raw
"""
import sys

from pyspark.sql import SparkSession

RAW = sys.argv[1] if len(sys.argv) > 1 else "Files/sales_raw"

spark = SparkSession.builder.appName("sjd_01_silver").getOrCreate()


def raw_view(table: str) -> None:
    """Expose one raw folder as a temporary view, so the rest of the job is plain Spark SQL."""
    (spark.read.parquet(f"{RAW}/{table}")
        .select("*", "_metadata.file_name")
        .createOrReplaceTempView(f"raw_{table}"))


for table in ["regions", "salespeople", "customers", "products", "sales"]:
    raw_view(table)

# Reference tables: full rebuild ---------------------------------------------------------------------------------

spark.sql("""
CREATE OR REPLACE TABLE silver_regions USING DELTA AS
SELECT
    CAST(region_id AS INT)        AS region_id,
    TRIM(region_name)             AS region_name,
    TRIM(country)                 AS country,
    current_timestamp()           AS loaded_at
FROM raw_regions
""")

spark.sql("""
CREATE OR REPLACE TABLE silver_salespeople USING DELTA AS
SELECT
    CAST(salesperson_id AS INT)   AS salesperson_id,
    TRIM(full_name)               AS full_name,
    CAST(region_id AS INT)        AS region_id,
    CAST(hire_date AS DATE)       AS hire_date,
    current_timestamp()           AS loaded_at
FROM raw_salespeople
""")

spark.sql("""
CREATE OR REPLACE TABLE silver_customers USING DELTA AS
SELECT
    CAST(customer_id AS INT)      AS customer_id,
    TRIM(customer_name)           AS customer_name,
    TRIM(segment)                 AS segment,
    TRIM(city)                    AS city,
    CAST(region_id AS INT)        AS region_id,
    CAST(created_date AS DATE)    AS created_date,
    current_timestamp()           AS loaded_at
FROM raw_customers
""")

spark.sql("""
CREATE OR REPLACE TABLE silver_products USING DELTA AS
SELECT
    CAST(product_id AS INT)            AS product_id,
    TRIM(product_name)                 AS product_name,
    TRIM(category)                     AS category,
    TRIM(subcategory)                  AS subcategory,
    CAST(unit_cost AS DECIMAL(10,2))   AS unit_cost,
    CAST(list_price AS DECIMAL(10,2))  AS list_price,
    current_timestamp()                AS loaded_at
FROM raw_products
""")

# Sales: incremental load ----------------------------------------------------------------------------------------
# The target table is created once. After that, MERGE inserts new order lines and updates any line that changed
# in the source. source_file keeps track of which monthly file each row came from.

spark.sql("""
CREATE TABLE IF NOT EXISTS silver_sales (
    order_line_id   BIGINT,
    order_id        BIGINT,
    order_date      DATE,
    customer_id     INT,
    product_id      INT,
    salesperson_id  INT,
    channel         STRING,
    quantity        INT,
    unit_price      DECIMAL(10,2),
    discount_pct    DECIMAL(5,4),
    source_file     STRING,
    loaded_at       TIMESTAMP
) USING DELTA
""")

spark.sql("""
CREATE OR REPLACE TEMPORARY VIEW sales_incoming AS
SELECT
    CAST(order_line_id AS BIGINT)        AS order_line_id,
    CAST(order_id AS BIGINT)             AS order_id,
    CAST(order_date AS DATE)             AS order_date,
    CAST(customer_id AS INT)             AS customer_id,
    CAST(product_id AS INT)              AS product_id,
    CAST(salesperson_id AS INT)          AS salesperson_id,
    TRIM(channel)                        AS channel,
    CAST(quantity AS INT)                AS quantity,
    CAST(unit_price AS DECIMAL(10,2))    AS unit_price,
    CAST(discount_pct AS DECIMAL(5,4))   AS discount_pct,
    file_name                            AS source_file,
    current_timestamp()                  AS loaded_at
FROM raw_sales
""")

spark.sql("""
MERGE INTO silver_sales AS target
USING sales_incoming AS source
    ON target.order_line_id = source.order_line_id
WHEN MATCHED AND (
       target.quantity     <> source.quantity
    OR target.unit_price   <> source.unit_price
    OR target.discount_pct <> source.discount_pct
    OR target.channel      <> source.channel
) THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *
""")

# Check: one row per monthly file goes to the job log ------------------------------------------------------------

spark.sql("""
SELECT source_file, COUNT(*) AS order_lines
FROM silver_sales
GROUP BY source_file
ORDER BY source_file
""").show(100, truncate=False)

total = spark.sql("SELECT COUNT(*) FROM silver_sales").collect()[0][0]
print(f"silver_sales: {total} order lines")
