-- Greater Manchester Police stopped reporting after June 2019, so it is
-- excluded throughout. Otherwise the national total falls for the wrong reason.
SELECT
    month,
    COUNT(*) AS burglaries
FROM crimes
WHERE crime_type = 'Burglary'
  AND force <> 'Greater Manchester Police'
GROUP BY month
ORDER BY month
