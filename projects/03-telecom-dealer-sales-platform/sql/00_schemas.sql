-- Layers inside the Fabric SQL database.
--   stg : exact copy of the file the pipeline just read (all text columns, no rules)
--   tmp : typed and cleaned version of stg, rebuilt on every run
--   pre : presentation tables; the Warehouse and other applications read from here
--   etl : control tables and procedures (source metadata, run log)
IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('tmp') IS NULL EXEC('CREATE SCHEMA tmp');
IF SCHEMA_ID('pre') IS NULL EXEC('CREATE SCHEMA pre');
IF SCHEMA_ID('etl') IS NULL EXEC('CREATE SCHEMA etl');
GO
