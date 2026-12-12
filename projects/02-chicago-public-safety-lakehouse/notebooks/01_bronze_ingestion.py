# 01 Bronze ingestion
# Pulls new Chicago crime records from the Socrata API and merges them
# into the bronze Delta table. Safe to run twice.

import requests
import pandas as pd
from pyspark.sql import functions as F
from delta.tables import DeltaTable

API_URL = "https://data.cityofchicago.org/resource/ijzp-q8t2.json"
BRONZE_TABLE = "bronze_crimes"
WATERMARK_TABLE = "watermark"

# Read the last loaded date. First run starts 30 days back.
try:
    last_date = spark.table(WATERMARK_TABLE).first()["last_loaded_date"]
except Exception:
    last_date = (pd.Timestamp.today() - pd.Timedelta(days=30)).strftime("%Y-%m-%d")

print("Loading records after", last_date)

params = {
    "$where": f"date > '{last_date}T00:00:00'",
    "$order": "date ASC",
    "$limit": 50000,
}
response = requests.get(API_URL, params=params, timeout=120)
response.raise_for_status()
records = response.json()
print("Records received:", len(records))

if records:
    pdf = pd.DataFrame(records)
    df = spark.createDataFrame(pdf)
    df = df.withColumn("ingested_at", F.current_timestamp())
    df = df.withColumn("source_file", F.lit("socrata_api"))

    if spark.catalog.tableExists(BRONZE_TABLE):
        target = DeltaTable.forName(spark, BRONZE_TABLE)
        (target.alias("t")
            .merge(df.alias("s"), "t.id = s.id")
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute())
    else:
        df.write.format("delta").saveAsTable(BRONZE_TABLE)

    new_watermark = df.agg(F.max("date")).first()[0][:10]
    spark.createDataFrame([(new_watermark,)], ["last_loaded_date"]) \
        .write.format("delta").mode("overwrite").saveAsTable(WATERMARK_TABLE)
    print("Bronze updated. New watermark:", new_watermark)
