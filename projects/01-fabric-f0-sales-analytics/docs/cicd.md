# CI/CD

Two pieces work together:

1. **Fabric Git integration** keeps the workspace items (Spark Job Definitions, lakehouse, semantic model, report, pipeline)
   versioned in this GitHub repository.
2. **A Fabric deployment pipeline** promotes the tested items from the development workspace to production.

A GitHub Actions workflow also validates the code in this repository on every push.

Reference: [Overview of Fabric Git integration](https://learn.microsoft.com/en-us/fabric/cicd/git-integration/intro-to-git-integration).

## Environments

| Workspace | Purpose | Connected to Git |
|---|---|---|
| `ws-sales-dev` | Build and test | Yes, branch `main`, folder `projects/01-fabric-f0-sales-analytics/workspace` |
| `ws-sales-prod` | What the business uses | No, it only receives deployments |

## 1. Connect the development workspace to GitHub

1. Your Fabric admin must enable the tenant settings that allow users to synchronize workspace items with Git
   repositories, including the one for GitHub.
2. In GitHub, create a fine grained personal access token with **Contents: Read and write** on this repository.
3. In `ws-sales-dev`, open **Workspace settings > Git integration**, choose **GitHub** and add the token.
4. Select the repository, branch `main` and the folder `projects/01-fabric-f0-sales-analytics/workspace`.
5. Select **Connect and sync**. The first commit writes every supported item to that folder.

From then on, the **Source control** pane shows what changed. Commit from Fabric with a clear message, the same way
you would from any editor.

## 2. Promote to production with a deployment pipeline

1. In Fabric, create the deployment pipeline `dp_sales` with two stages: **Development** and **Production**.
2. Assign `ws-sales-dev` to Development and `ws-sales-prod` to Production.
3. Add **deployment rules** in Production so the semantic model points to the production lakehouse. After the first deployment, check that each Spark Job
   Definition in Production uses the production `lh_sales` as its default lakehouse.
4. Select **Deploy** to promote. Compare stages before each deployment to see exactly what will change.

## 3. Validation on every push (GitHub Actions)

`.github/workflows/validate.yml` at the root of this repository runs on every push and pull request:

- Lints the Python code with `ruff`.
- Checks that every Spark job compiles.
- Runs the data generator and confirms it stays under 2,000 rows.

## Working agreement

- Build and test in `ws-sales-dev`.
- Commit to Git from the Source control pane.
- Deploy to `ws-sales-prod` with the deployment pipeline, never by editing production directly.
