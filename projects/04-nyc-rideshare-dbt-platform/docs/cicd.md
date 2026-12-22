# CI/CD

Three pieces work together:

| Piece | What it does | When |
|---|---|---|
| GitHub Actions: `test` | Runs the full dbt project on DuckDB with 6,000 real trips: build, incremental load, and a rerun that must not duplicate anything | Every pull request and every push to `main` that touches this project |
| GitHub Actions: `publish` | Pushes the `dbt` folder to the branch `dbt/04-nyc-rideshare`, the one the Fabric dbt job reads | After `test` passes on `main` |
| Fabric Git integration and deployment pipeline | Versions the Fabric items and promotes them from dev to prod | When you sync the workspace and deploy |

The workflow is [`.github/workflows/dbt-04-nyc-rideshare.yml`](../../../.github/workflows/dbt-04-nyc-rideshare.yml).

## Environments

| Environment | Workspace | dbt job branch |
|---|---|---|
| Development | `ws-rideshare-dev` | `dbt/04-nyc-rideshare` |
| Production | `ws-rideshare-prod` | `dbt/04-nyc-rideshare` (after the change is merged and tested) |

## 1. Test every change on a sample

The pull request check does not need Fabric or any secret. It builds the bronze table in DuckDB from the two sample
files in [`ci/sample`](../ci/sample/) and runs:

1. `dbt build` with August.
2. `dbt build` again after adding September, to test the incremental model.
3. `dbt build` a third time and checks that `fct_trips` still has 5,989 rows.

A model that does not compile, a broken test or a duplicated month makes the check red, and the pull request cannot
be merged if you protect `main` (*Settings > Branches > Require status checks*).

## 2. Publish the dbt branch

The Fabric dbt job needs `dbt_project.yml` at the root of the branch it reads, and this repository holds many
projects. After the tests pass on `main`, the `publish` job runs:

```bash
git subtree split --prefix projects/04-nyc-rideshare-dbt-platform/dbt -b dbt-release
git push --force origin dbt-release:dbt/04-nyc-rideshare
```

The branch only ever contains code that passed the tests.

## 3. Version and promote the Fabric items

1. In `ws-rideshare-dev`, open **Workspace settings > Git integration**, connect GitHub and choose a folder such as
   `fabric-items/04`. Commit the Spark jobs, the dbt job, the pipeline, the semantic model and the report.
2. Create a **deployment pipeline** with two stages, Development (`ws-rideshare-dev`) and Production
   (`ws-rideshare-prod`).
3. Add deployment rules for production: the default lakehouse of the Spark jobs and the warehouse of the dbt job
   point to the production items.
4. Deploy. In production, run the pipeline once by hand before turning on its schedule.

## Working agreement

- Nobody edits models in production. Every change goes through a pull request.
- A new rule in `int_trips__validated` comes with its value in `audit_trip_quality`'s `accepted_values` test.
- If the sample stops being representative (for example TLC adds a column), refresh it with one more month.
