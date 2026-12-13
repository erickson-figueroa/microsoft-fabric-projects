# Cost control

The goal of this project is to show that a complete Fabric solution can run on a pay as you go capacity and to
know exactly what it costs.

## Where the money goes

| Item | How it is billed | What keeps it low in this project |
|---|---|---|
| F0 capacity | CU hours consumed, per billing category, through on demand billing | Small data, small Spark pool, daily schedule, capacity paused when idle |
| OneLake storage | Per GB per month, does not consume capacity units, keeps charging when the capacity is paused | Only the clean silver and gold Delta tables live in OneLake |
| ADLS Gen2 storage | Per GB per month, plus transactions | Raw Parquet files stay here and are read through a shortcut, never copied |

References: [On-demand billing](https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing),
[OneLake consumption](https://learn.microsoft.com/en-us/fabric/onelake/onelake-consumption),
[OneLake storage tiers](https://learn.microsoft.com/en-us/fabric/onelake/onelake-storage-tiers).
Prices change by region: check the official Azure pricing pages for yours.

## Why the raw files stay in ADLS Gen2

The raw layer is history: every monthly file the business ever sent. It is written once and read rarely.
Keeping it in your own storage account means:

- You decide its storage tier and retention, for example cool or cold tiers for old months.
- Fabric reads it in place through a OneLake shortcut, so the raw data is not stored twice.
- If you move away from Fabric or pause it for months, the raw history is still yours and still accessible.

OneLake keeps only what people query: the silver and gold tables.

## Budget with email alerts

Spending limits in Fabric protect each category. A budget in Azure Cost Management watches the whole subscription,
so it also covers the storage account and anything else you create there.

- Scope: the subscription. Reset period: monthly. Amount: 30 CAD.
- Alerts on actual cost at 50 %, 80 % and 100 %, sent by email.
- A budget never stops a resource. It only warns you, so keep the Fabric spending limits too.

Azure portal → your subscription → Budgets → Add → name, monthly, amount → Next → alert conditions → email → Create.

## How to measure the real cost

1. Install the **Microsoft Fabric Capacity Metrics** app and connect it to the F0 capacity. It shows the CU
   consumption per item and per operation (Spark jobs, pipeline, semantic model, report queries).
2. In the Azure portal, open **Cost Management** for the resource group `rg-fabric-f0-sales` and filter by the last
   30 days. It shows the F0 charges and the storage account charges.
3. Record the numbers in the table below after each test period.

## Real cost of this project

| Period | Pipeline runs | F0 (USD) | ADLS Gen2 (USD) | OneLake (USD) | Total (USD) |
|---|---|---|---|---|---|
| Build and recording | | | | | |
| First 30 days of daily runs | | | | | |

## Checklist when you finish

- [ ] Pause the F0 capacity in the Azure portal.
- [ ] Disable the pipeline schedule if you do not need daily runs.
- [ ] To remove everything, delete the Fabric workspaces and run `infra/teardown.sh`.
