-- Points of sale on the map. The activation events (cleaned by python/activation_events_cleaner.py) carry the seller,
-- the point of sale and the coordinates of every new SIM activation. The map uses the latest valid coordinates per point
-- of sale, and sales are matched by seller and point of sale.

CREATE TABLE stg.PosActivationEvents (
    event_id NVARCHAR(50), activated_at NVARCHAR(30), seller_id NVARCHAR(30), point_of_sale_id NVARCHAR(20),
    sim_serial NVARCHAR(40), activation_type NVARCHAR(30), latitude NVARCHAR(30), longitude NVARCHAR(30),
    source_file NVARCHAR(400)
);
CREATE TABLE pre.PointOfSaleLocation (
    PointOfSaleId NVARCHAR(20)  NOT NULL PRIMARY KEY,
    SellerId      NVARCHAR(30)  NOT NULL,
    Latitude      DECIMAL(9,6)  NOT NULL,
    Longitude     DECIMAL(9,6)  NOT NULL,
    LastActivation DATETIME2(0) NOT NULL,
    Activations   INT           NOT NULL,
    UpdatedAt     DATETIME2(0)  NOT NULL DEFAULT SYSUTCDATETIME()
);
GO

CREATE OR ALTER PROCEDURE pre.usp_Prod_PointOfSaleLocation @PipelineRunId VARCHAR(100)
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    DECLARE @RunLogId BIGINT, @Rows BIGINT;
    EXEC etl.usp_RunLog_Start @PipelineRunId, 'PosActivationEvents', 'prod', @RunLogId OUTPUT;
    BEGIN TRY
        ;WITH ev AS (
            SELECT point_of_sale_id AS PointOfSaleId, seller_id AS SellerId,
                   TRY_CONVERT(DATETIME2(0), activated_at) AS ActivatedAt,
                   TRY_CONVERT(DECIMAL(9,6), latitude) AS Latitude, TRY_CONVERT(DECIMAL(9,6), longitude) AS Longitude
            FROM stg.PosActivationEvents
        ), last_valid AS (
            SELECT PointOfSaleId, SellerId, Latitude, Longitude, ActivatedAt,
                   COUNT(*) OVER (PARTITION BY PointOfSaleId) AS Activations,
                   ROW_NUMBER() OVER (PARTITION BY PointOfSaleId ORDER BY ActivatedAt DESC) AS rn
            FROM ev
            WHERE Latitude IS NOT NULL AND Longitude IS NOT NULL AND ActivatedAt IS NOT NULL
        )
        MERGE pre.PointOfSaleLocation AS t
        USING (SELECT * FROM last_valid WHERE rn = 1) AS s ON t.PointOfSaleId = s.PointOfSaleId
        WHEN MATCHED AND s.ActivatedAt > t.LastActivation THEN
            UPDATE SET SellerId = s.SellerId, Latitude = s.Latitude, Longitude = s.Longitude,
                       LastActivation = s.ActivatedAt, Activations = t.Activations + s.Activations,
                       UpdatedAt = SYSUTCDATETIME()
        WHEN NOT MATCHED THEN
            INSERT (PointOfSaleId, SellerId, Latitude, Longitude, LastActivation, Activations)
            VALUES (s.PointOfSaleId, s.SellerId, s.Latitude, s.Longitude, s.ActivatedAt, s.Activations);
        SET @Rows = @@ROWCOUNT;
        EXEC etl.usp_RunLog_End @RunLogId, 'Succeeded', @RowsInserted = @Rows;
    END TRY
    BEGIN CATCH
        DECLARE @Err NVARCHAR(4000) = ERROR_MESSAGE();
        EXEC etl.usp_RunLog_End @RunLogId, 'Failed', @ErrorMessage = @Err;
        THROW;
    END CATCH
END;
GO
