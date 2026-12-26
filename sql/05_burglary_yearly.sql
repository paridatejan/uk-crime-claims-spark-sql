-- Year-on-year change, using only years with all 12 months of data.
WITH yearly AS (
    SELECT
        year(month)     AS year,
        SUM(burglaries) AS burglaries
    FROM burglary_monthly
    GROUP BY year(month)
    HAVING COUNT(*) = 12
)
SELECT
    year,
    burglaries,
    burglaries - LAG(burglaries) OVER (ORDER BY year) AS change,
    ROUND(100.0 * (burglaries / LAG(burglaries) OVER (ORDER BY year) - 1), 1) AS pct_change
FROM yearly
ORDER BY year
