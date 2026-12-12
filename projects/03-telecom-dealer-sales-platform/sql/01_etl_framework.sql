-- Metadata driven control. The ingestion pipeline reads etl.SourceConfig to know which Lakehouse folders to copy,
-- into which staging table, and which procedures to call after the copy. Adding a new source is a new row here.

CREATE TABLE etl.SourceConfig (
    SourceName      VARCHAR(100)  NOT NULL PRIMARY KEY,   -- same name as the SharePoint and Lakehouse folder
    LakehouseFolder VARCHAR(200)  NOT NULL,
    FileFormat      VARCHAR(10)   NOT NULL,               -- csv | txt
    Delimiter       VARCHAR(5)    NOT NULL DEFAULT ',',
    StagingTable    SYSNAME       NOT NULL,
    TempProcedure   SYSNAME       NOT NULL,
    ProdProcedure   SYSNAME       NOT NULL,
    LoadOrder       INT           NOT NULL,               -- dimensions first, facts last
    IsActive        BIT           NOT NULL DEFAULT 1,
    NotifyTo        VARCHAR(500)  NOT NULL                -- owners who receive the run emails for this source
);
GO

CREATE TABLE etl.RunLog (
    RunLogId      BIGINT IDENTITY(1,1) PRIMARY KEY,
    PipelineRunId VARCHAR(100)  NOT NULL,                 -- @pipeline().RunId from Fabric
    SourceName    VARCHAR(100)  NOT NULL,
    Step          VARCHAR(50)   NOT NULL,                 -- copy | temp | prod | delete
    StartedAt     DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME(),
    EndedAt       DATETIME2(0)  NULL,
    Status        VARCHAR(20)   NOT NULL DEFAULT 'Running',  -- Running | Succeeded | Failed
    RowsRead      BIGINT        NULL,
    RowsInserted  BIGINT        NULL,
    RowsUpdated   BIGINT        NULL,
    RowsRejected  BIGINT        NULL,
    ErrorMessage  NVARCHAR(4000) NULL
);
GO

CREATE OR ALTER PROCEDURE etl.usp_GetSourcesToLoad
AS
BEGIN
    SET NOCOUNT ON;
    SELECT SourceName, LakehouseFolder, FileFormat, Delimiter, StagingTable, TempProcedure, ProdProcedure, NotifyTo
    FROM etl.SourceConfig
    WHERE IsActive = 1
    ORDER BY LoadOrder;
END;
GO

CREATE OR ALTER PROCEDURE etl.usp_RunLog_Start
    @PipelineRunId VARCHAR(100), @SourceName VARCHAR(100), @Step VARCHAR(50), @RunLogId BIGINT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO etl.RunLog (PipelineRunId, SourceName, Step) VALUES (@PipelineRunId, @SourceName, @Step);
    SET @RunLogId = SCOPE_IDENTITY();
END;
GO

CREATE OR ALTER PROCEDURE etl.usp_RunLog_End
    @RunLogId BIGINT, @Status VARCHAR(20), @RowsRead BIGINT = NULL, @RowsInserted BIGINT = NULL,
    @RowsUpdated BIGINT = NULL, @RowsRejected BIGINT = NULL, @ErrorMessage NVARCHAR(4000) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE etl.RunLog
    SET EndedAt = SYSUTCDATETIME(), Status = @Status, RowsRead = @RowsRead, RowsInserted = @RowsInserted,
        RowsUpdated = @RowsUpdated, RowsRejected = @RowsRejected, ErrorMessage = @ErrorMessage
    WHERE RunLogId = @RunLogId;
END;
GO

-- Summary the pipeline sends in the success email.
CREATE OR ALTER PROCEDURE etl.usp_RunSummary @PipelineRunId VARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    SELECT SourceName,
           MAX(CASE WHEN Step = 'prod' THEN RowsInserted END) AS RowsInserted,
           MAX(CASE WHEN Step = 'prod' THEN RowsUpdated END)  AS RowsUpdated,
           SUM(ISNULL(RowsRejected, 0))                       AS RowsRejected,
           DATEDIFF(SECOND, MIN(StartedAt), MAX(EndedAt))     AS Seconds,
           CASE WHEN SUM(CASE WHEN Status = 'Failed' THEN 1 ELSE 0 END) > 0 THEN 'Failed' ELSE 'Succeeded' END AS Status
    FROM etl.RunLog
    WHERE PipelineRunId = @PipelineRunId
    GROUP BY SourceName
    ORDER BY SourceName;
END;
GO
