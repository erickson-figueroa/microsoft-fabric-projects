# Chicago Public Safety Lakehouse on Microsoft Fabric

A medallion lakehouse that takes daily crime records from the City of Chicago open data portal and turns them into clean, trusted tables for Power BI.

## The business problem

A public safety team receives a new file of crime records every day. The raw file has duplicate rows, missing locations, dates in text format and crime types written in many ways. Analysts spend hours cleaning it in Excel before they can answer simple questions. Which districts had more incidents this month. Which crime types are growing. How many cases ended in an arrest.

This project fixes that. A Data Factory pipeline loads the new data every day. PySpark notebooks clean it in steps. Power BI reads the final tables with Direct Lake, so reports are fast and always current.

## Architecture

![Architecture](architecture.png)

The flow has three layers. Bronze keeps the raw file exactly as it arrived. Silver cleans and checks the data. Gold holds small summary tables made for reporting. This is the medallion pattern, and it is the pattern most Fabric teams use in production.

## Tech stack

- Microsoft Fabric Lakehouse with Delta tables
- Data Factory pipeline for daily orchestration
- PySpark notebooks for bronze, silver and gold
- Spark SQL for analysis queries
- Power BI semantic model with Direct Lake
- Data quality checks with quarantine table for bad rows

## Data source

Chicago Crimes, 2001 to present, City of Chicago open data.
https://data.cityofchicago.org/Public-Safety/Crimes-2001-to-Present/ijzp-q8t2

A small sample is in the data folder. The full download is a CSV of several gigabytes, so for this project we pull the last 30 days through the Socrata API. The API call is in the bronze notebook.

## How to build it, step by step

1. Create a Fabric workspace on a trial capacity. Name it ChicagoSafety.
2. Create a Lakehouse called lh_chicago_safety.
3. Upload the sample CSV to the Files area, in a folder called landing.
4. Create a notebook and paste the code from notebooks/01_bronze_ingestion.py. Run it. Check the bronze_crimes table.
5. Create a second notebook with notebooks/02_silver_cleaning.py. Run it. Check silver_crimes and the quarantine table.
6. Create a third notebook with notebooks/03_gold_aggregation.py. Run it. Check the three gold tables.
7. Open the SQL analytics endpoint and run the queries in notebooks/04_spark_sql_queries.sql.
8. Build a Data Factory pipeline that runs the three notebooks in order. The pipeline definition is in pipeline/pipeline.json, and the manual steps are in pipeline/README.md.
9. Schedule the pipeline once a day at 6 in the morning.
10. Create a Power BI semantic model on the gold tables with Direct Lake. Build one page with incidents by district, trend by month and arrest rate.

## Incremental loads

The bronze notebook does not reload everything. It reads a watermark table with the last loaded date, pulls only newer records from the API, and merges them into the Delta table with MERGE on the record id. If the pipeline runs twice, nothing duplicates. That detail matters in real jobs, and it is easy to show on video.

## Data quality

The silver notebook checks four rules. The id is not null. The date parses. Latitude and longitude are inside the Chicago area when present. The primary type is not empty. Rows that fail go to a quarantine table with the reason, so nothing is lost in silence.

## Cost and capacity notes

This runs fine on a Fabric trial or the smallest F capacity. The sample is small and the daily load is a few thousand rows. On a paid F2 capacity the daily run costs cents. Direct Lake avoids import refresh costs because Power BI reads the Delta files directly.

## Results

With the sample data the gold layer answers the three business questions in seconds. Incidents by district and month, top crime types, and arrest rate by type. The quarantine table shows exactly which rows were rejected and why.

## What I learned

The hard part is not the code. The hard part is deciding the rules. What counts as a bad row. What to do with missing locations. How to reload a day without duplicates. Fabric makes the tools easy. The engineering is in those decisions, and that is what this project shows.
