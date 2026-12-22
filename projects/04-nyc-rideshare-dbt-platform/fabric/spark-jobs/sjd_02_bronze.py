"""Spark Job Definition 2: load the raw files into the bronze Delta table.

Reads each monthly Parquet file from Files/raw/tlc/fhvhv/ and writes it to the Delta table
bronze_fhvhv_trips, partitioned by trip_month. The data is kept exactly as TLC publishes it,
with three columns added: trip_month, source_file and ingested_at.

Each month replaces only its own partition, so running the job twice never duplicates trips.

Command line arguments:
    --months 2026-08 2026-09     months to load or reload
                                 (default: the files in the raw folder whose month is not in the table yet)
"""
import argparse

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

RAW_FOLDER = "Files/raw/tlc/fhvhv"
TABLE = "bronze_fhvhv_trips"


def available_months(spark: SparkSession) -> list[str]:
    jvm = spark._jvm
    folder = jvm.org.apache.hadoop.fs.Path(RAW_FOLDER)
    fs = folder.getFileSystem(spark._jsc.hadoopConfiguration())
    names = [status.getPath().getName() for status in fs.listStatus(folder)]
    return sorted(n.removeprefix("fhvhv_tripdata_").removesuffix(".parquet") for n in names if n.endswith(".parquet"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", nargs="*", default=[])
    args = parser.parse_args()

    spark = SparkSession.builder.appName("sjd_02_bronze").getOrCreate()
    table_exists = spark.catalog.tableExists(TABLE)
    months = args.months
    if not months:
        loaded = set()
        if table_exists:
            loaded = {row[0].strftime("%Y-%m") for row in spark.table(TABLE).select("trip_month").distinct().collect()}
        months = [m for m in available_months(spark) if m not in loaded]
        if not months:
            print("No new months to load.")

    for month in months:
        source_file = f"fhvhv_tripdata_{month}.parquet"
        trips = (
            spark.read.parquet(f"{RAW_FOLDER}/{source_file}")
            .withColumn("trip_month", F.to_date(F.lit(f"{month}-01")))
            .withColumn("source_file", F.lit(source_file))
            .withColumn("ingested_at", F.current_timestamp())
        )

        writer = trips.write.format("delta").option("mergeSchema", "true")
        if table_exists:
            # replace only this month's partition
            writer.mode("overwrite").option("replaceWhere", f"trip_month = '{month}-01'").saveAsTable(TABLE)
        else:
            writer.mode("overwrite").partitionBy("trip_month").saveAsTable(TABLE)
            table_exists = True

        rows = spark.table(TABLE).where(F.col("trip_month") == f"{month}-01").count()
        print(f"{source_file}: {rows:,} rows in {TABLE}")

    spark.stop()


if __name__ == "__main__":
    main()
