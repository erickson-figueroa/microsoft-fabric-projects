# Power BI report and Copilot

Report name: **Northpeak Sales Overview**, built on the `sm_sales` Direct Lake model in the same workspace.

## Page 1: Overview

| Area | Visual | Fields |
|---|---|---|
| Top row | 4 cards | Net Sales, Margin %, Orders, Average Order Value |
| Left | Line chart | Net Sales and Net Sales PY by `month_year` |
| Right | Bar chart | Net Sales by region |
| Bottom left | Bar chart | Net Sales by category |
| Bottom right | Table | Top 10 products: product_name, Net Sales, Margin %, Units Sold |
| Slicers | Year, channel, segment | From the dimensions |

## Page 2: Sales team

| Visual | Fields |
|---|---|
| Table | salesperson, region, Net Sales, Margin %, Orders, Salesperson Rank |
| Bar chart | Net Sales YoY % by salesperson |
| Matrix | region by channel, Net Sales |

## Design

- Colors: navy `#243e80`, blue `#336eb6`, yellow `#f3cc3e` for highlights, light gray `#cfd1d3` for gridlines.
- One message per visual, titles that state the answer (for example "Central is the top region").
- Number format: thousands with no decimals on cards, percentages with one decimal.

## What the demo data shows

These numbers come from the generated data set (January 2025 to November 2026), so you can check your build:

- Net sales of 563,987.19 with a 45.4% margin across 1,003 orders.
- Clear seasonality: sales peak from May to July and drop in January and February.
- Central, East and West carry most of the revenue. Canada and Mexico are smaller markets.
- Camping and Hiking are the top categories.

## Copilot

### Copilot in the report

Open the report in edit mode, open the Copilot pane and ask:

- "Create a page that summarizes net sales and margin by region and category."
- "Summarize the main trends of this report in three points."

Review the page it creates and keep only what adds value.

### Fabric data agent

1. In `ws-sales-dev`, create a **Data agent** named `da_sales`.
2. Add `lh_sales` as the data source and select only the gold tables.
3. In the instructions, describe the business: fiscal year equals calendar year, net sales already include
   discounts, margin is net sales minus cost.
4. Test questions:
   - "What were net sales by region in 2026?"
   - "Which five products had the highest margin last quarter?"
   - "How did June 2026 compare with June 2025?"

Compare the answers with the report. When they match, the agent is ready to share.

If Copilot or the data agent is not available on F0 in your region, scale the capacity to F2 for this step and
return it to F0 when you finish.
