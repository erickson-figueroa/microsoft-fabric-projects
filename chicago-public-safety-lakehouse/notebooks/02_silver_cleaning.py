# 02 Silver cleaning and data quality
# Cleans bronze, sends bad rows to quarantine with the reason.

from pyspark.sql import functions as F

bronze = spark.table("bronze_crimes")

clean = (bronze
    .withColumn("incident_date", F.to_timestamp("date"))
    .withColumn("primary_type", F.upper(F.trim(F.col("primary_type"))))
    .withColumn("district", F.col("district").cast("int"))
    .withColumn("latitude", F.col("latitude").cast("double"))
    .withColumn("longitude", F.col("longitude").cast("double"))
    .withColumn("arrest", F.col("arrest").cast("boolean"))
    .withColumn("domestic", F.col("domestic").cast("boolean"))
    .dropDuplicates(["id"]))

# Quality rules
clean = clean.withColumn("reject_reason",
    F.when(F.col("id").isNull(), "missing id")
     .when(F.col("incident_date").isNull(), "bad date")
     .when(F.col("primary_type").isNull() | (F.col("primary_type") == ""), "missing type")
     .when(F.col("latitude").isNotNull() &
           ((F.col("latitude") < 41.6) | (F.col("latitude") > 42.1)), "latitude out of range")
     .otherwise(F.lit(None)))

good = clean.filter(F.col("reject_reason").isNull()).drop("reject_reason")
bad = clean.filter(F.col("reject_reason").isNotNull())

good.write.format("delta").mode("overwrite") \
    .option("overwriteSchema", "true").saveAsTable("silver_crimes")
bad.write.format("delta").mode("append").saveAsTable("quarantine_crimes")

print("Silver rows:", good.count())
print("Quarantine rows:", bad.count())
bad.groupBy("reject_reason").count().show()
