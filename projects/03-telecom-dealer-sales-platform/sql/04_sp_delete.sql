-- Empties staging and temp for one source after presentation is loaded. Table names come from etl.SourceConfig,
-- never from free text, and are quoted, so the dynamic SQL cannot be abused.

CREATE OR ALTER PROCEDURE etl.usp_Delete_StagingAndTemp
    @PipelineRunId VARCHAR(100), @SourceName VARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @RunLogId BIGINT, @Stg SYSNAME, @Tbl SYSNAME, @Sql NVARCHAR(400);
    SELECT @Stg = StagingTable FROM etl.SourceConfig WHERE SourceName = @SourceName AND IsActive = 1;
    IF @Stg IS NULL THROW 50001, 'Unknown or inactive source', 1;
    SET @Tbl = PARSENAME(@Stg, 1);

    EXEC etl.usp_RunLog_Start @PipelineRunId, @SourceName, 'delete', @RunLogId OUTPUT;
    BEGIN TRY
        SET @Sql = N'TRUNCATE TABLE stg.' + QUOTENAME(@Tbl) + N'; TRUNCATE TABLE tmp.' + QUOTENAME(@Tbl) + N';';
        EXEC sys.sp_executesql @Sql;
        EXEC etl.usp_RunLog_End @RunLogId, 'Succeeded';
    END TRY
    BEGIN CATCH
        DECLARE @Err NVARCHAR(4000) = ERROR_MESSAGE();
        EXEC etl.usp_RunLog_End @RunLogId, 'Failed', @ErrorMessage = @Err;
        THROW;
    END CATCH
END;
GO
