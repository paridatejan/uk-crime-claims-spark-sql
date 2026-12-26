-- Coverage checks that decide which periods and forces can be compared.
SELECT
    force,
    COUNT(*)                                                     AS crimes,
    MIN(month)                                                   AS first_month,
    MAX(month)                                                   AS last_month,
    COUNT(DISTINCT month)                                        AS months_reported,
    ROUND(100.0 * AVG(CASE WHEN lsoa_code IS NULL THEN 1 ELSE 0 END), 1) AS pct_no_location
FROM crimes
GROUP BY force
ORDER BY months_reported, force
