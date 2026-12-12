# Results

## Before

- Nine systems sent weekly files to SharePoint, some tables between 10 and 20 GB each week.
- People downloaded the files by hand, built the reports, kept a backup of every folder, deleted backups older than a
  month and watched each weekly run.
- The SharePoint site ran out of space and the process became impossible to manage by hand.
- Numbers arrived late, with duplicates and differences between versions of the same file.

## After

| Area | Result |
|---|---|
| Automation | 100% of the weekly process runs without people: arrival, backup, retention, cleaning, load, model refresh and notification |
| Cost | Close to **85% lower** cost compared with the previous process (client figure) |
| Platform size | Runs on an **F2** capacity, the second smallest Fabric SKU |
| Data volume | Columns and rows the reports do not use never reach Fabric, so storage and compute stay small |
| Quality | Duplicates removed by key, invalid rows rejected and counted, coordinates validated before they reach the map |
| Reliability | A failed step stops the run, keeps the files, emails the owner and never reaches presentation |
| Traceability | Same folder tree from SharePoint to the Lakehouse; every step recorded in `etl.RunLog` |
| Decisions | Sales sees the new week as soon as it loads, with alerts on stock, inactive points of sale and performance |
| Reuse | A new source is a new row in `etl.SourceConfig` plus two procedures that follow the same pattern |
| Openness | Other applications read the same Azure SQL database the reports use, one version of the truth |

## What the business does differently

- Logistics sends SIM cards based on the low stock alert instead of waiting for a call.
- Supervisors start the week with the list of points of sale without sales and the ones never activated.
- Management compares income (commissions, salvage, recharges) against outflows (activation cost, SIM cost, point of
  sale commissions, charge backs) by province and by month, and sees the net result at once.
- The top and bottom 100 lists turn a network of tens of thousands of points of sale into a short list to act on.
