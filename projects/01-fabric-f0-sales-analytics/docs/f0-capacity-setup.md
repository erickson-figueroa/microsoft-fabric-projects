# Create and configure a Fabric F0 capacity

F0 is a Fabric capacity with zero provisioned capacity units and no fixed monthly cost. You pay only for the
capacity units (CU hours) your workloads actually consume, through on demand billing. At the time of writing F0
is in **preview**, so details can change.

Official documentation:
[On-demand billing overview](https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing) and
[Set up on-demand billing](https://learn.microsoft.com/en-us/fabric/enterprise/on-demand-billing-setup).

## What you need

- An Azure subscription where you can create resources.
- A Microsoft Entra ID work account that can sign in to Fabric.
- On demand quota in the region you choose. Some regions start at zero; if the portal blocks the creation,
  request quota for that region first.

## Create the capacity

1. In the Azure portal, search for **Microsoft Fabric** and select **Create**.
2. Pick the subscription and the resource group `rg-fabric-f0-sales`.
3. Name the capacity, for example `fabricf0sales`, and choose the **same region** you will use for the storage account.
4. Size: select **F0**.
5. Capacity administrator: your user.
6. Select **Review + create**, then **Create**.

## Set spending guardrails

In the Fabric admin portal go to **Capacity settings**, open your F0 capacity and then **On-demand billing**.

- Set a **limit per billing category** in CU hours. The limit works on a rolling 24 hour window.
- The limit is checked every few minutes and work that is already running finishes, so treat it as a guardrail,
  not a hard stop.
- **Spark does not have a category limit by default.** Turn on its setting and set a low maximum number of
  capacity units for Spark. For this project a small value is enough because the data has fewer than 2,000 rows.

## Assign the workspace

1. In Fabric, create the workspace `ws-sales-dev`.
2. Open **Workspace settings**, then **License info**, and assign it to the F0 capacity.
3. Repeat for `ws-sales-prod` (used by the deployment pipeline in [cicd.md](cicd.md)).

## Pause when you are not working

Pause the capacity from the Azure portal whenever you are not building, recording or running the pipeline.
Storage in OneLake and in the storage account is billed separately and keeps being charged while the capacity is
paused. In this project it is a few megabytes.

You can move the capacity to a paid size (for example F2) when you need it and come back to F0 later.
