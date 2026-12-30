-- Dispatch operations analysis queries (SQLite)
-- Each query is preceded by a "-- name:" marker; dispatch_report.py
-- parses this file, runs every query, and writes one sheet per query.

-- name: on_time_summary
SELECT
    COUNT(*)                                        AS total_loads,
    SUM(on_time)                                    AS on_time_loads,
    COUNT(*) - SUM(on_time)                         AS late_loads,
    ROUND(100.0 * SUM(on_time) / COUNT(*), 1)       AS on_time_pct
FROM loads;

-- name: driver_performance
SELECT
    driver,
    COUNT(*)                                        AS loads,
    SUM(miles)                                      AS total_miles,
    ROUND(SUM(revenue), 2)                          AS total_revenue,
    ROUND(SUM(revenue) / SUM(miles), 2)             AS revenue_per_mile,
    ROUND(100.0 * SUM(on_time) / COUNT(*), 1)       AS on_time_pct
FROM loads
GROUP BY driver
ORDER BY total_revenue DESC;

-- name: lane_revenue
SELECT
    origin || ' -> ' || destination                 AS lane,
    COUNT(*)                                        AS loads,
    ROUND(AVG(miles), 0)                            AS avg_miles,
    ROUND(SUM(revenue), 2)                          AS total_revenue,
    ROUND(AVG(revenue), 2)                          AS avg_revenue_per_load,
    ROUND(100.0 * SUM(on_time) / COUNT(*), 1)       AS on_time_pct
FROM loads
GROUP BY origin, destination
ORDER BY total_revenue DESC;

-- name: delay_reasons
SELECT
    delay_reason,
    COUNT(*)                                        AS late_loads,
    ROUND(100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM loads WHERE on_time = 0), 1)
                                                    AS share_of_late_pct
FROM loads
WHERE on_time = 0
GROUP BY delay_reason
ORDER BY late_loads DESC;

-- name: weekly_trend
SELECT
    strftime('%Y-W%W', pickup_date)                 AS week,
    COUNT(*)                                        AS loads,
    SUM(miles)                                      AS total_miles,
    ROUND(SUM(revenue), 2)                          AS revenue,
    ROUND(100.0 * SUM(on_time) / COUNT(*), 1)       AS on_time_pct
FROM loads
GROUP BY week
ORDER BY week;
