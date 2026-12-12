# 03 Gold aggregation
# Small summary tables for Power BI Direct Lake.

from pyspark.sql import functions as F

silver = spark.table("silver_crimes")
silver = silver.withColumn("year_month", F.date_format("incident_date", "yyyy-MM"))

by_district = (silver.groupBy("year_month", "district")
    .agg(F.count("*").alias("incidents"),
         F.sum(F.when(F.col("arrest"), 1).otherwise(0)).alias("arrests"))
    .withColumn("arrest_rate", F.round(F.col("arrests") / F.col("incidents"), 4)))
by_district.write.format("delta").mode("overwrite").saveAsTable("gold_by_district_month")

by_type = (silver.groupBy("year_month", "primary_type")
    .agg(F.count("*").alias("incidents"),
         F.sum(F.when(F.col("arrest"), 1).otherwise(0)).alias("arrests"),
         F.sum(F.when(F.col("domestic"), 1).otherwise(0)).alias("domestic_cases"))
    .withColumn("arrest_rate", F.round(F.col("arrests") / F.col("incidents"), 4)))
by_type.write.format("delta").mode("overwrite").saveAsTable("gold_by_type_month")

daily = (silver.groupBy(F.to_date("incident_date").alias("incident_day"))
    .agg(F.count("*").alias("incidents")))
daily.write.format("delta").mode("overwrite").saveAsTable("gold_daily_trend")

print("Gold tables ready")
by_district.orderBy(F.desc("incidents")).show(10)
