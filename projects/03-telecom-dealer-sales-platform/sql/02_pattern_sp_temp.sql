-- Pattern: stg -> tmp. One procedure like this per source table.
-- "Example" and its columns are placeholders; the real tables and rules are confidential.

CREATE TABLE stg.Example (            -- same columns as the file, all text, filled by the Copy activity
    BusinessKey NVARCHAR(200) NULL,
    Attribute1  NVARCHAR(400) NULL,
    Amount      NVARCHAR(100) NULL,
    EventDate   NVARCHAR(100) NULL,
    SourceFile  NVARCHAR(400) NULL
);
CREATE TABLE tmp.Example (            -- typed copy; same structure as pre.Example
    BusinessKey NVARCHAR(50)  NOT NULL,
    Attribute1  NVARCHAR(200) NULL,
    Amount      DECIMAL(18,2) NULL,
    EventDate   DATE          NOT NULL,
    SourceFile  NVARCHAR(400) NULL,
    RowHash     VARBINARY(32) NOT NULL
);
GO

CREATE OR ALTER PROCEDURE tmp.usp_Temp_Example
    @PipelineRunId VARCHAR(100)
WITH ENCRYPTION                      -- production procedures are encrypted: business rules stay private
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    DECLARE @RunLogId BIGINT, @Read BIGINT, @Kept BIGINT;
    EXEC etl.usp_RunLog_Start @PipelineRunId, 'Example', 'temp', @RunLogId OUTPUT;

    BEGIN TRY
        TRUNCATE TABLE tmp.Example;
        SELECT @Read = COUNT(*) FROM stg.Example;

        WITH typed AS (
            SELECT LTRIM(RTRIM(BusinessKey))                                   AS BusinessKey,
                   NULLIF(LTRIM(RTRIM(Attribute1)), '')                        AS Attribute1,
                   TRY_CONVERT(DECIMAL(18,2), REPLACE(Amount, ',', ''))        AS Amount,
                   COALESCE(TRY_CONVERT(DATE, EventDate, 23), TRY_CONVERT(DATE, EventDate, 103)) AS EventDate,
                   SourceFile
            FROM stg.Example
        ), ranked AS (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY BusinessKey, EventDate ORDER BY SourceFile DESC) AS rn
            FROM typed
            WHERE BusinessKey <> '' AND EventDate IS NOT NULL       -- rows without key or date are rejected
        )
        INSERT INTO tmp.Example (BusinessKey, Attribute1, Amount, EventDate, SourceFile, RowHash)
        SELECT BusinessKey, Attribute1, Amount, EventDate, SourceFile,
               HASHBYTES('SHA2_256', CONCAT_WS('|', Attribute1, Amount))
        FROM ranked
        WHERE rn = 1;                                                -- duplicates across files keep the newest

        SET @Kept = @@ROWCOUNT;
        DECLARE @Dropped BIGINT = @Read - @Kept;                     -- rejected rows plus duplicates
        EXEC etl.usp_RunLog_End @RunLogId, 'Succeeded', @RowsRead = @Read, @RowsInserted = @Kept,
             @RowsRejected = @Dropped;
    END TRY
    BEGIN CATCH
        DECLARE @Err NVARCHAR(4000) = ERROR_MESSAGE();
        EXEC etl.usp_RunLog_End @RunLogId, 'Failed', @ErrorMessage = @Err;
        THROW;                                                       -- the pipeline catches it and sends the email
    END CATCH
END;
GO
