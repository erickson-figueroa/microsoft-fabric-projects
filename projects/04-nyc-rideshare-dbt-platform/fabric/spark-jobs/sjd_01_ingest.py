"""Spark Job Definition 1: download the monthly TLC trip files into the lakehouse.

Downloads the High Volume For-Hire Vehicle (Uber, Lyft) trip file of each month from the public
NYC TLC site and stores it, unchanged, in Files/raw/tlc/fhvhv/ of the default lakehouse.

A month that is already in the lakehouse is skipped, so the job can run again safely.
Use --force to download a month again (TLC sometimes republishes a file).

Command line arguments (set them in the Spark Job Definition or in the pipeline activity):
    --months 2026-08 2026-09     months to load (default: the latest month TLC has published)
    --force                      download again even if the file is already there
"""
import argparse
import datetime as dt
import os
import tempfile
import urllib.error
import urllib.request

from pyspark.sql import SparkSession

BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
RAW_FOLDER = "Files/raw/tlc/fhvhv"
CHUNK = 8 * 1024 * 1024


def latest_published_month(today: dt.date) -> str:
    """TLC publishes each month about two months later, so try the last three months."""
    for back in range(1, 4):
        year, month = today.year, today.month - back
        while month <= 0:
            year, month = year - 1, month + 12
        candidate = f"{year}-{month:02d}"
        request = urllib.request.Request(f"{BASE_URL}/fhvhv_tripdata_{candidate}.parquet", method="HEAD")
        try:
            with urllib.request.urlopen(request, timeout=30):
                return candidate
        except urllib.error.HTTPError:
            continue
    raise SystemExit("No TLC file found for the last three months.")


def download(url: str, target: str) -> int:
    """Stream the file to the driver's local disk; returns the size in bytes."""
    size = 0
    with urllib.request.urlopen(url, timeout=120) as response, open(target, "wb") as out:
        while True:
            block = response.read(CHUNK)
            if not block:
                break
            out.write(block)
            size += len(block)
    return size


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", nargs="*", default=[])
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    spark = SparkSession.builder.appName("sjd_01_ingest").getOrCreate()
    jvm = spark._jvm
    hadoop_conf = spark._jsc.hadoopConfiguration()
    months = args.months or [latest_published_month(dt.date.today())]

    for month in months:
        name = f"fhvhv_tripdata_{month}.parquet"
        target = jvm.org.apache.hadoop.fs.Path(f"{RAW_FOLDER}/{name}")
        fs = target.getFileSystem(hadoop_conf)

        if fs.exists(target) and not args.force:
            print(f"{name}: already in the lakehouse, skipped")
            continue

        local = os.path.join(tempfile.gettempdir(), name)
        size = download(f"{BASE_URL}/{name}", local)
        # copy from the driver's disk to OneLake and delete the local copy
        fs.copyFromLocalFile(True, True, jvm.org.apache.hadoop.fs.Path(f"file://{local}"), target)
        print(f"{name}: {size / 1024 / 1024:,.1f} MB saved to {RAW_FOLDER}")

    spark.stop()


if __name__ == "__main__":
    main()
