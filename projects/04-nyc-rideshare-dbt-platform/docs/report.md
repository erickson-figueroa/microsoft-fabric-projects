# Power BI report

The report `rpt_rideshare` has four pages on the `sm_rideshare` Direct Lake model. Every number below comes from
the real data of August and September 2026.

## Page 1: Market

| Visual | Fields |
|---|---|
| Cards | Trips, Rider Total, Platform Take %, Average Fare, Trips MoM % |
| Donut | Market Share % by `dim_company[company_name]` |
| Line chart | Trips by `dim_date[date_key]` and company |
| Bar chart | Trips by `dim_zone[borough]` |
| Table | Top 10 pickup zones by Trips |

What it shows for September 2026: **20,967,144 trips**, Uber with **73.5%** and Lyft with **26.5%**. LaGuardia
(446,729 pickups) and JFK (374,182) are the busiest pickup zones.

## Page 2: Driver economics

| Visual | Fields |
|---|---|
| Cards | Base Fare, Driver Pay, Platform Margin, Driver Share % |
| Clustered bar | Driver Share % and Platform Take % by company |
| Line chart | Platform Take % by day and company |
| Matrix | Average Fare, Average Driver Pay, Fare per Mile, Tipped Trips % by company |

What it shows for September 2026:

| Company | Average fare | Driver share | Platform take | Tipped trips |
|---|---|---|---|---|
| Uber | $28.98 | 78.2% | 21.8% | 17.6% |
| Lyft | $27.46 | 75.8% | 24.2% | 22.8% |

Riders paid **$750.1 million** in total (fare, taxes, fees and tips). Drivers received **$465.2 million**, and the
platforms kept an estimated **$134.0 million** from the base fare.

## Page 3: Service

| Visual | Fields |
|---|---|
| Matrix heat map | Trips by `pickup_hour` (rows) and `dim_date[day_name]` (columns), conditional formatting |
| Bar chart | Average Wait (min) by borough |
| Line chart | Average Wait (min) by `pickup_hour` and company |
| Card | Airport Trips % |

What it shows: the peak hour is **18:00**. Waits are shortest in Manhattan (median 4.3 minutes) and longest in
Staten Island (5.5). **8.8%** of trips pay the airport fee.

## Page 4: Data quality

| Visual | Fields |
|---|---|
| Card | Valid Trips % |
| Bar chart | Checked Trips by `audit_trip_quality[check_result]` (without "valid") |
| Table | trip_month, check_result, trips |

What it shows: **99.9%** of trips pass the rules every month. The main rejection is "no fare" (15,512 trips in
September).

## Design

- One accent color per company, used in every page: Uber dark gray, Lyft magenta.
- Titles that say the answer, for example "Lyft keeps 2.4 points more of each fare than Uber".
- A slicer for month and company on every page, synced.

## Copilot

With Copilot enabled on the capacity, open the report and ask, for example:

- "Which borough has the longest average wait?"
- "Compare the platform take of Uber and Lyft by week."
- "Which pickup zones grew the most from August to September?"

Copilot answers from the same measures, so the numbers match the pages.
