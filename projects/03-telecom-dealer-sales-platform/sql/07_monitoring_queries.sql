-- Last run per source
SELECT SourceName, MAX(EndedAt) AS LastEnd,
       MAX(CASE WHEN Step = 'prod' THEN RowsInserted END) AS LastInserted
FROM etl.RunLog
WHERE Status = 'Succeeded'
GROUP BY SourceName
ORDER BY LastEnd DESC;

-- Failures in the last 30 days
SELECT StartedAt, SourceName, Step, ErrorMessage
FROM etl.RunLog
WHERE Status = 'Failed' AND StartedAt >= DATEADD(DAY, -30, SYSUTCDATETIME())
ORDER BY StartedAt DESC;

-- Weekly volume trend per source (rows reaching presentation)
SELECT SourceName, DATEPART(ISO_WEEK, StartedAt) AS IsoWeek,
       SUM(ISNULL(RowsInserted, 0) + ISNULL(RowsUpdated, 0)) AS RowsChanged
FROM etl.RunLog
WHERE Step = 'prod'
GROUP BY SourceName, DATEPART(ISO_WEEK, StartedAt)
ORDER BY SourceName, IsoWeek;
