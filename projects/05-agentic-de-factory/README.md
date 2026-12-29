# DE Factory: an agentic data engineering factory on Microsoft Fabric

**[See the animation](https://erickson-figueroa.github.io/de-factory/)** · [Leer en español](README.es.md)

This is how I run data engineering projects today. A client project moves through 9 departments, each one run by an
AI agent with a clear job. **Claude Code** is the plant manager: it plans, delegates to the department agents and
puts the work together. **Codex** is an independent auditor that reviews what another agent built. I am the director:
I talk to the client, make the decisions and approve 4 gates. Nothing moves to the next phase without my approval.

All the heavy work happens in a **local workshop** (Spark, SQL Server, dbt and Airflow in Docker) that is 100%
compatible with Microsoft Fabric. Fabric is the final destination: the data reaches it ready, tested and reconciled,
so the client's capacity is not spent on trial and error.

![DE Factory architecture](images/architecture_en.png)

## The 9 departments

| # | Department | Agent | What it delivers | Gate |
|---|---|---|---|---|
| 1 | Discovery | `de-discovery` | Measurable requirements, each with the test that checks it | Scope |
| 2 | Architecture | `de-architect` | ADRs, diagram and capacity cost | Architecture |
| 3 | Ingestion | `de-ingestion` | Landing with Polars and the bronze layer with Spark Job Definitions | |
| 4 | Transformation | `de-transform` | dbt models in T-SQL: staging, intermediate and marts | |
| 5 | Quality | `de-quality` | dbt tests, reconciliation with the source and the Fabric T-SQL checker | |
| 6 | Semantics and BI | `de-bi` | Direct Lake semantic model, DAX measures and the Power BI report as code | |
| 7 | CI/CD deployment | `de-release` | Deployment to Fabric through the API, validated against the local numbers | Production |
| 8 | Operations and FinOps | `de-ops` | Budget alerts, capacity paused when idle, runbook | |
| 9 | Handover | `de-docs` | Director's report, step by step guide, documentation | Handover |

Each agent is a Claude Code subagent with its own skills: dbt on Fabric, the medallion pattern, Power BI through MCP,
T-SQL modernization and the gates.

## The rehearsal: a full project from source to Power BI

To prove the factory works end to end, I ran a complete project for a fictional client, **Altamar Distribución**, a
Toronto distributor with warehouses in Toronto, Montreal and Vancouver. Sales live in an ERP on SQL Server, inventory
in CSV files exported by the warehouse, and the USD to CAD rate was copied by hand: every month end took 3 days of
Excel and nobody trusted the margin. The data is generated and carries the kind of problems real data has.

| Step | Where | Result |
|---|---|---|
| Profiling of 3 sources | Polars, local | Duplicates, contradictions and missing rates found before modeling |
| Bronze | Spark 4.1 in Docker, then the same `.py` as a Fabric Spark Job Definition | 112 s in Fabric |
| Silver, gold and audit | dbt with T-SQL on SQL Server, then on the Fabric Warehouse | 60 of 60 tests in both |
| Semantic model | TMDL generated as code, Direct Lake | 7 tables, 8 relationships, 11 DAX measures |
| Validation | DAX queries through the Power BI API | 9 of 9 metrics equal to the local numbers |
| Report | Power BI report generated as code, published with fabric-cicd | 3 pages, 23 visuals |
| Independent review | Codex, 3 rounds on the dbt models and the Spark job | Approved |

The first deployment found 3 differences between SQL Server and Fabric Warehouse: the Lakehouse SQL endpoint hides
`timestamp_ntz` columns, Fabric is case sensitive, and it does not resolve a CTE inside `OUTER APPLY`. All 3 were
fixed and the local workshop now catches them on its own, before anything reaches Fabric.

| Sales and margin | Targets by sales rep | Inventory |
|---|---|---|
| ![Sales](images/report_page_1.png) | ![Targets](images/report_page_2.png) | ![Inventory](images/report_page_3.png) |

**[Download the executive report (PDF)](docs/altamar_executive_report.pdf)**, exported from Fabric after the deployment.

## What it looks like in Fabric

The deploy creates one workspace with 6 items, all from code: a Lakehouse with landing files and bronze tables, the
Spark Job Definition, a Warehouse with the dbt schemas, a Direct Lake semantic model and the report.
[Each component explained with screenshots](docs/fabric-deployment.md).

| Lineage | Warehouse schemas | Semantic model |
|---|---|---|
| ![Lineage](images/fabric/02_lineage.png) | ![Schemas](images/fabric/06_warehouse_schemas.png) | ![Model](images/fabric/08_semantic_model.png) |

## Stack

| Layer | Local workshop | Microsoft Fabric |
|---|---|---|
| Extraction and profiling | Python, Polars | Spark Job Definition |
| Bronze | PySpark 4.1, Delta 4.2 (Docker, with Spark UI and History Server) | Lakehouse, Delta |
| Silver and gold | dbt with T-SQL on SQL Server 2022 | dbt on the Warehouse |
| Orchestration | Apache Airflow 2.10 (Docker) | Data Factory pipeline or Airflow job |
| Semantic model and report | TMDL and report definition as code | Direct Lake, Power BI |
| Deployment | Fabric REST API, OneLake and fabric-cicd | Workspace, items and refresh |
| Agents | Claude Code (main), Codex (review), MCP for Power BI and Fabric | |

## About the source code

The factory's source code (agents, skills, templates, Docker services and the rehearsal project) is private. This page,
the animation, the screenshots and the executive report show what it does and the results it gives. If you want to see
it working on your own data, [write to me on LinkedIn](https://www.linkedin.com/in/erickson-figueroa).

## Limits I keep in mind

- Agents make mistakes with confidence. That is why there are automated tests, a review by a different agent and 4
  gates where a person decides.
- The Power BI MCP is installed read only and with pinned versions. Write access is only for development, never
  against a client's production.
- The rehearsal runs on a Fabric trial capacity. The cost of a paid capacity is measured from day one with budget
  alerts.
- The client in the rehearsal is fictional and the data is generated. No client data is ever published.

---

© 2026 Erickson Figueroa, OneCore Data. All rights reserved. This project is not covered by the MIT license of the
rest of the repository.


Erickson Figueroa · [OneCore Data](https://www.youtube.com/@onecoredata) ·
[LinkedIn](https://www.linkedin.com/in/erickson-figueroa)
