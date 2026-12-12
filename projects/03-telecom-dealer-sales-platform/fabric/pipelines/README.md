# Data pipelines

Four Data Factory pipelines live in the folder `CONFIDENCIAL_Data_Pipelines` of the DEV workspace
(see `../../images/screenshots/fabric-workspace-pipelines.jpg`).

| Pipeline | When | What it does |
|---|---|---|
| `pl_IngestFilesToStaging` | Weekly, after the Python upload finishes | Reads `etl.SourceConfig` and, for every active source, copies its Lakehouse folder into the matching `stg` table |
| `pl_IngestDataToPresentation` | Right after the first one | Calls `sp_Temp`, `sp_Prod` and `sp_Delete` per source in `LoadOrder`, deletes the processed files, loads the Warehouse and refreshes both semantic models |
| `pl_IngestHistoricalData` | On demand | Same steps over the historical folders, used for the first load and for backfills |
| `pl_test_lab` | Development only | Sandbox to test a new source before it gets a row in `etl.SourceConfig` |

The production names in the screenshots are `pl_IngesFilesToStaging` and `pl_IngesDataToPresentation` (typo kept in the
tenant). This documentation uses the corrected names.

## pl_IngestFilesToStaging

```
Lookup  lkp_Sources            → EXEC etl.usp_GetSourcesToLoad
ForEach fe_Source (sequential: false, batch 4)
 └─ Until  until_CopyOk         (expression: @equals(variables('copyOk'), true), timeout 01:00:00)
     ├─ Script       log_start  → etl.usp_RunLog_Start (step = copy)
     ├─ Copy data    cp_ToStg   Lakehouse Files/@{item().LakehouseFolder}/*.csv.gz  →  ETL_DB @{item().StagingTable}
     │                          (pre-copy script: TRUNCATE TABLE @{item().StagingTable})
     ├─ Set variable copyOk = true          (on success)
     └─ Wait 5 min + attempt counter        (on failure; after 3 attempts → Office 365 Outlook: fail email)
```

## pl_IngestDataToPresentation

```
Lookup  lkp_Sources            → EXEC etl.usp_GetSourcesToLoad   (ordered: dimensions, then facts)
ForEach fe_Source (sequential: true)
 ├─ Stored procedure  sp_Temp     @{item().TempProcedure}  (@PipelineRunId = @pipeline().RunId)
 │    └─ on failure → Office 365 Outlook: fail email to @{item().NotifyTo}, then Fail activity
 ├─ Stored procedure  sp_Prod     @{item().ProdProcedure}
 │    └─ on failure → fail email + Fail activity
 ├─ Stored procedure  sp_Delete   etl.usp_Delete_StagingAndTemp
 └─ Delete            del_Files   Lakehouse Files/@{item().LakehouseFolder}  (only after sp_Prod succeeded)
Stored procedure  dwh loads       dwh_project: dbo.usp_Load_Dim*, dbo.usp_Load_Fact*
Semantic model refresh            sm_PuntoVenta, sm_ComisionesCuentas
Lookup  lkp_Summary               → EXEC etl.usp_RunSummary @PipelineRunId
Office 365 Outlook                success email with the summary table (rows inserted and updated per source)
```

Design notes:

- **The order matters.** Dimensions load before facts so every key exists when the fact arrives. `LoadOrder` in
  `etl.SourceConfig` holds that order, not the pipeline.
- **Files are deleted only after presentation is loaded.** If anything fails, the files stay in the Lakehouse and the
  next run starts from them. Nothing is lost and nothing needs to be downloaded again.
- **Each source has its owners.** `NotifyTo` sends the emails of a source to the people responsible for it, so a
  failure in commissions does not flood the inventory team.

`pl_IngestDataToPresentation.json` in this folder is a trimmed export of the activity graph with connection ids removed.
