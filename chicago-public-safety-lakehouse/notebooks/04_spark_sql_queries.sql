-- Spark SQL analysis on the gold and silver tables

-- Top districts this month
SELECT district, incidents, arrests, arrest_rate
FROM gold_by_district_month
WHERE year_month = date_format(current_date(), 'yyyy-MM')
ORDER BY incidents DESC
LIMIT 10;

-- Crime types growing month over month
SELECT primary_type, year_month, incidents,
       incidents - LAG(incidents) OVER (PARTITION BY primary_type ORDER BY year_month) AS change_vs_prev
FROM gold_by_type_month
ORDER BY primary_type, year_month;

-- Arrest rate by crime type
SELECT primary_type, SUM(incidents) AS incidents,
       ROUND(SUM(arrests) / SUM(incidents), 4) AS arrest_rate
FROM gold_by_type_month
GROUP BY primary_type
ORDER BY incidents DESC;

-- Busiest hours of the day
SELECT HOUR(incident_date) AS hour_of_day, COUNT(*) AS incidents
FROM silver_crimes
GROUP BY HOUR(incident_date)
ORDER BY hour_of_day;
