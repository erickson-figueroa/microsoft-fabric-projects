"""Build the bronze table in a local DuckDB file, the same way the Spark job does in Fabric.

Used by the pull request checks (with the small sample in ci/sample) and to test with full months
on your machine. Each file must be named like TLC publishes it: fhvhv_tripdata_YYYY-MM.parquet.

    python ci/build_bronze_duckdb.py --db ci.duckdb ci/sample/*.parquet
"""
import argparse
import re
from pathlib import Path

import duckdb


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="ci.duckdb")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    con = duckdb.connect(args.db)
    con.execute("create schema if not exists dbo")
    for file in sorted(args.files):
        month = re.search(r"(\d{4})-(\d{2})", Path(file).name)
        if not month:
            raise SystemExit(f"Cannot read the month from the file name: {file}")
        trip_month = f"{month.group(1)}-{month.group(2)}-01"
        select = f"""
            select *, date '{trip_month}' as trip_month, '{Path(file).name}' as source_file,
                   current_timestamp as ingested_at
            from read_parquet('{file}')"""
        exists = con.execute(
            "select count(*) from information_schema.tables "
            "where table_schema = 'dbo' and table_name = 'bronze_fhvhv_trips'"
        ).fetchone()[0]
        if exists:
            # same rule as the Spark job: a month is replaced, never appended twice
            con.execute(f"delete from dbo.bronze_fhvhv_trips where trip_month = date '{trip_month}'")
            con.execute(f"insert into dbo.bronze_fhvhv_trips by name {select}")
        else:
            con.execute(f"create table dbo.bronze_fhvhv_trips as {select}")
        rows = con.execute(
            f"select count(*) from dbo.bronze_fhvhv_trips where trip_month = date '{trip_month}'"
        ).fetchone()[0]
        print(f"{Path(file).name}: {rows:,} rows")
    con.close()


if __name__ == "__main__":
    main()
