# Semantic model: sm_sales

**Storage mode:** Direct Lake on the `lh_sales` lakehouse.
**Created from:** the lakehouse, with *New semantic model*, selecting only the gold tables.

## Tables

| Table | Type | Key | Rows (demo data) |
|---|---|---|---|
| gold_fact_sales | Fact | order_line_id | 1,692 |
| gold_dim_date | Dimension (date table) | date_key | 730 |
| gold_dim_customer | Dimension | customer_id | 150 |
| gold_dim_product | Dimension | product_id | 40 |
| gold_dim_salesperson | Dimension | salesperson_id | 12 |

## Relationships

All relationships are many to one, single direction, from the fact to each dimension.

| From (many) | To (one) |
|---|---|
| gold_fact_sales[date_key] | gold_dim_date[date_key] |
| gold_fact_sales[customer_id] | gold_dim_customer[customer_id] |
| gold_fact_sales[product_id] | gold_dim_product[product_id] |
| gold_fact_sales[salesperson_id] | gold_dim_salesperson[salesperson_id] |

## Model settings

- Mark `gold_dim_date` as the date table, using the `date` column.
- Sort `month_name` by `month` and `month_year` by `year_month_key`.
- Hide the key columns and the raw amount columns. Report authors use the measures.
- Format `Margin %`, `Discount %` and `Net Sales YoY %` as percentages with one decimal.
- Measures are in [measures.dax](measures.dax).

## Row level security

Role **Regional Manager** filters `gold_dim_customer[region]` so each manager only sees their region.
For the demo, test it with *View as* and pick the role, for example with `[region] = "West"`.

## Why Direct Lake

| Mode | Where the data lives | Speed | Freshness |
|---|---|---|---|
| Import | Copied into the model | Fast | Needs a scheduled refresh that copies everything again |
| DirectQuery | Stays in the source, queried live | Slower, every visual sends a query | Always current |
| **Direct Lake** | Stays in OneLake as Delta, read straight into memory | Fast, close to Import | A light refresh (framing) picks up new Delta data |

Direct Lake gives Import level speed without copying the data into the model, which also keeps the refresh cheap
on a pay as you go capacity.
