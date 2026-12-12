-- Runs in the Warehouse (dwh_project). Fabric lets a Warehouse query other items of the same workspace by name, so the
-- star schema is loaded straight from the presentation layer of the SQL database (ETL_DB) through its SQL analytics
-- endpoint. Pattern shown for one dimension and one fact; real columns are confidential.

CREATE OR ALTER PROCEDURE dbo.usp_Load_DimExample
AS
BEGIN
    SET NOCOUNT ON;
    DELETE FROM dbo.DimExample;
    INSERT INTO dbo.DimExample (ExampleSK, BusinessKey, Attribute1, FechaInsercion)
    SELECT ExampleSK, BusinessKey, Attribute1, InsertedAt
    FROM ETL_DB.pre.Example;
END;
GO

CREATE OR ALTER PROCEDURE dbo.usp_Load_FactExample @FromDate DATE
AS
BEGIN
    SET NOCOUNT ON;
    DELETE FROM dbo.FactExample WHERE EventDate >= @FromDate;          -- reload only the weeks that arrived
    INSERT INTO dbo.FactExample (ExampleSK, DateSK, EventDate, Amount)
    SELECT e.ExampleSK, CONVERT(INT, FORMAT(e.EventDate, 'yyyyMMdd')), e.EventDate, e.Amount
    FROM ETL_DB.pre.Example AS e
    WHERE e.EventDate >= @FromDate;
END;
GO
