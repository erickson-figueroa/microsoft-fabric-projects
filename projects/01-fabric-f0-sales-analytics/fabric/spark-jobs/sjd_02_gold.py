"""Spark Job Definition 02 - Gold: star schema for Power BI.

Builds the dimension and fact tables that the Direct Lake semantic model reads.
At this data size a full rebuild of the gold layer takes seconds, so every table is recreated from silver.
That keeps the logic simple and the result always consistent with silver.
"""
from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("sjd_02_gold").getOrCreate()

spark.sql("""
CREATE OR REPLACE TABLE gold_dim_date USING DELTA AS
WITH bounds AS (
    SELECT
        trunc(MIN(order_date), 'YEAR')                           AS first_day,
        last_day(add_months(trunc(MAX(order_date), 'YEAR'), 11)) AS last_day
    FROM silver_sales
)
SELECT
    CAST(date_format(d, 'yyyyMMdd') AS INT)  AS date_key,
    d                                        AS date,
    year(d)                                  AS year,
    quarter(d)                               AS quarter,
    concat('Q', quarter(d))                  AS quarter_name,
    month(d)                                 AS month,
    date_format(d, 'MMMM')                   AS month_name,
    date_format(d, 'MMM yyyy')               AS month_year,
    CAST(date_format(d, 'yyyyMM') AS INT)    AS year_month_key,
    dayofweek(d)                             AS day_of_week,
    date_format(d, 'EEEE')                   AS day_name
FROM bounds
LATERAL VIEW explode(sequence(first_day, last_day, INTERVAL 1 DAY)) AS d
""")

spark.sql("""
CREATE OR REPLACE TABLE gold_dim_customer USING DELTA AS
SELECT
    c.customer_id,
    c.customer_name,
    c.segment,
    c.city,
    r.region_name AS region,
    r.country,
    c.created_date
FROM silver_customers c
LEFT JOIN silver_regions r ON r.region_id = c.region_id
""")

spark.sql("""
CREATE OR REPLACE TABLE gold_dim_product USING DELTA AS
SELECT product_id, product_name, category, subcategory, unit_cost, list_price
FROM silver_products
""")

spark.sql("""
CREATE OR REPLACE TABLE gold_dim_salesperson USING DELTA AS
SELECT
    s.salesperson_id,
    s.full_name   AS salesperson,
    r.region_name AS region,
    s.hire_date
FROM silver_salespeople s
LEFT JOIN silver_regions r ON r.region_id = s.region_id
""")

spark.sql("""
CREATE OR REPLACE TABLE gold_fact_sales USING DELTA AS
SELECT
    s.order_line_id,
    s.order_id,
    CAST(date_format(s.order_date, 'yyyyMMdd') AS INT)                      AS date_key,
    s.customer_id,
    s.product_id,
    s.salesperson_id,
    s.channel,
    s.quantity,
    s.unit_price,
    s.discount_pct,
    CAST(s.quantity * s.unit_price AS DECIMAL(12,2))                        AS gross_amount,
    CAST(s.quantity * s.unit_price * s.discount_pct AS DECIMAL(12,2))       AS discount_amount,
    CAST(s.quantity * s.unit_price * (1 - s.discount_pct) AS DECIMAL(12,2)) AS net_amount,
    CAST(s.quantity * p.unit_cost AS DECIMAL(12,2))                         AS cost_amount,
    CAST(s.quantity * s.unit_price * (1 - s.discount_pct) - s.quantity * p.unit_cost AS DECIMAL(12,2)) AS margin_amount
FROM silver_sales s
JOIN silver_products p ON p.product_id = s.product_id
""")

# Check: net sales and margin by month go to the job log --------------------------------------------------------

spark.sql("""
SELECT d.year, d.month_name, ROUND(SUM(f.net_amount), 2) AS net_sales, ROUND(SUM(f.margin_amount), 2) AS margin
FROM gold_fact_sales f
JOIN gold_dim_date d ON d.date_key = f.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month
""").show(100, truncate=False)
