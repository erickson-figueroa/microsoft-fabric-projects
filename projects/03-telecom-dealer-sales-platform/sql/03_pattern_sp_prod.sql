-- Pattern: tmp -> pre with MERGE. Same table structure in tmp and pre, so one procedure shape serves every table.

CREATE TABLE pre.Example (
    ExampleSK   INT IDENTITY(1,1) PRIMARY KEY,
    BusinessKey NVARCHAR(50)  NOT NULL,
    Attribute1  NVARCHAR(200) NULL,
    Amount      DECIMAL(18,2) NULL,
    EventDate   DATE          NOT NULL,
    SourceFile  NVARCHAR(400) NULL,
    RowHash     VARBINARY(32) NOT NULL,
    InsertedAt  DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME(),
    UpdatedAt   DATETIME2(0)  NULL,
    CONSTRAINT UQ_pre_Example UNIQUE (BusinessKey, EventDate)
);
GO

CREATE OR ALTER PROCEDURE pre.usp_Prod_Example
    @PipelineRunId VARCHAR(100)
WITH ENCRYPTION
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    DECLARE @RunLogId BIGINT;
    DECLARE @changes TABLE (Action NVARCHAR(10));
    EXEC etl.usp_RunLog_Start @PipelineRunId, 'Example', 'prod', @RunLogId OUTPUT;

    BEGIN TRY
        BEGIN TRANSACTION;
        MERGE pre.Example AS t
        USING tmp.Example AS s
           ON t.BusinessKey = s.BusinessKey AND t.EventDate = s.EventDate
        WHEN MATCHED AND t.RowHash <> s.RowHash THEN          -- only rows that really changed are updated
            UPDATE SET Attribute1 = s.Attribute1, Amount = s.Amount, SourceFile = s.SourceFile,
                       RowHash = s.RowHash, UpdatedAt = SYSUTCDATETIME()
        WHEN NOT MATCHED BY TARGET THEN
            INSERT (BusinessKey, Attribute1, Amount, EventDate, SourceFile, RowHash)
            VALUES (s.BusinessKey, s.Attribute1, s.Amount, s.EventDate, s.SourceFile, s.RowHash)
        OUTPUT $action INTO @changes;
        COMMIT;

        DECLARE @Ins BIGINT = (SELECT COUNT(*) FROM @changes WHERE Action = 'INSERT');
        DECLARE @Upd BIGINT = (SELECT COUNT(*) FROM @changes WHERE Action = 'UPDATE');
        EXEC etl.usp_RunLog_End @RunLogId, 'Succeeded', @RowsInserted = @Ins, @RowsUpdated = @Upd;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK;                           -- a failed week never reaches presentation
        DECLARE @Err NVARCHAR(4000) = ERROR_MESSAGE();
        EXEC etl.usp_RunLog_End @RunLogId, 'Failed', @ErrorMessage = @Err;
        THROW;
    END CATCH
END;
GO
