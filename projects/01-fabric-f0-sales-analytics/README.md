# 02. Sales analytics on a Microsoft Fabric F0 capacity

[Leer en español](README.es.md)

A complete sales analytics solution on Microsoft Fabric, built on the pay as you go **F0** capacity: raw files in
Azure, a OneLake shortcut, Spark SQL transformations, a Direct Lake semantic model, a Power BI report, Copilot,
automated daily runs and CI/CD with GitHub.

![Architecture](images/architecture.png)

## The business problem

Northpeak Outdoor Supply, a fictional outdoor gear distributor in the United States, Canada and Mexico, sends its
sales as monthly Parquet files. Management wants one trusted report with sales, margin, products, regions and the
sales team, and wants to ask questions about the numbers in plain language.

The company is small. It wants the full Fabric stack, but it cannot justify a capacity running all month.
The question this project answers: **can a professional Fabric solution run on F0, paying only for what runs, and
what does it really cost?**

## What was built

| Layer | What it does | Where |
|---|---|---|
| Demo data | Seeded generator, 1,899 rows across 5 tables, one sales file per month | [data-generator](data-generator/) |
| Raw storage | ADLS Gen2 account, no public access, Entra ID only, deployed with Bicep | [infra](infra/) |
| Ingestion | OneLake shortcut: Fabric reads the raw files in place, nothing is copied | [step 4](docs/step-by-step.md#4-create-the-lakehouse-and-the-onelake-shortcut) |
| Silver | Spark SQL, typed and cleaned, sales loaded incrementally with `MERGE` | [sjd_01_silver](fabric/spark-jobs/sjd_01_silver.py) |
| Gold | Star schema: one fact table and four dimensions | [sjd_02_gold](fabric/spark-jobs/sjd_02_gold.py) |
| Data quality | Seven checks logged on every run; a failure stops the pipeline | [sjd_03_quality](fabric/spark-jobs/sjd_03_quality.py) |
| Semantic model | Direct Lake, DAX measures, time intelligence, row level security | [semantic-model](fabric/semantic-model/) |
| Report | Power BI overview and sales team pages | [report.md](docs/report.md) |
| AI | Copilot in Power BI and a Fabric data agent over the gold tables | [report.md](docs/report.md#copilot) |
| Orchestration | Daily pipeline with model refresh and email alert on failure | [pipeline.md](fabric/pipeline/pipeline.md) |
| CI/CD | Git integration with GitHub, deployment pipeline Dev to Prod, validation workflow | [cicd.md](docs/cicd.md) |

## Results with the demo data

The generator is seeded, so your build should show exactly these numbers:

| Metric | Value |
|---|---|
| Order lines loaded | 1,692 (January 2025 to November 2026) |
| Orders | 1,003 |
| Net sales | 563,987.19 |
| Margin | 45.4% |
| Top region | Central |
| Top category | Camping |
| Quality checks | 7 of 7 passed |
| Incremental load | Adding November grows silver from 1,616 to 1,692 rows; running it again adds nothing |

## Cost

On F0 there is no fixed monthly fee. You pay for the capacity units each workload consumes, plus storage.
The raw history stays in your own ADLS Gen2 account and only the clean tables live in OneLake.
How to measure it and the real numbers for this project are in [cost-control.md](docs/cost-control.md).

## Key decisions

- **F0 instead of a reserved size:** no fixed cost for a light workload, with spending limits per category.
- **Raw data in ADLS Gen2 through a shortcut:** stored once, under your control, read in place.
- **One lakehouse and Spark SQL:** one engine and fewer items to secure and deploy.
- **Incremental silver, full rebuild of gold:** simple and always consistent at this size.
- **Direct Lake:** Import level speed without copying the data into the model.

The full reasoning and the trade-offs are in [decisions.md](docs/decisions.md).

## Build it yourself

1. [Create and configure the F0 capacity](docs/f0-capacity-setup.md)
2. [Follow the step by step guide](docs/step-by-step.md)
3. [Review the architecture](docs/architecture.md)

Requirements: an Azure subscription, a Fabric enabled Microsoft Entra ID account, the Azure CLI and Python 3.10 or later.

## Repository layout

```
01-fabric-f0-sales-analytics/
├── data-generator/      generate_sales_data.py, requirements.txt
├── infra/               main.bicep, deploy.sh, upload_data.sh, teardown.sh
├── fabric/
│   ├── spark-jobs/      sjd_01_silver, sjd_02_gold, sjd_03_quality (Spark Job Definitions)
│   ├── semantic-model/  model.md, measures.dax
│   └── pipeline/        pipeline.md
├── docs/                step-by-step, architecture, F0 setup, cost control, report, CI/CD, decisions
└── images/              architecture diagram
```

## Video

The full build is on the OneCore Data YouTube channel:
[Microsoft Fabric Projects](https://www.youtube.com/playlist?list=PLN_xEmlF6Bbk) (English) and
[Proyectos de Microsoft Fabric](https://www.youtube.com/playlist?list=PLVFcgPUzk-WI) (Spanish).

---

Built by Erickson Figueroa, [OneCore Data](https://www.youtube.com/@onecoredata). Microsoft Fabric Architecture, AI-Ready.
