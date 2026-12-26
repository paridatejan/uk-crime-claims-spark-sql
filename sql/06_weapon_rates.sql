-- Weapon offences ending in prison, per 100,000 residents, by local authority.
-- The LEFT JOIN starts from the population table, so areas with no incidents
-- still count towards the number of residents.
WITH incidents AS (
    SELECT lsoa_code, COUNT(*) AS incidents
    FROM crimes
    WHERE crime_type = 'Possession of weapons'
      AND outcome = 'Offender sent to prison'   -- not suspended sentences
      AND lsoa_code IS NOT NULL
    GROUP BY lsoa_code
),
by_authority AS (
    SELECT
        a.local_authority,
        SUM(COALESCE(i.incidents, 0)) AS incidents,
        SUM(a.population)             AS population
    FROM areas a
    LEFT JOIN incidents i ON i.lsoa_code = a.lsoa_code
    GROUP BY a.local_authority
    HAVING SUM(a.population) >= 100000          -- small areas give unstable rates
)
SELECT
    RANK() OVER (ORDER BY incidents / population DESC) AS rank,
    local_authority,
    incidents,
    population,
    ROUND(100000.0 * incidents / population, 2)        AS rate_per_100k
FROM by_authority
ORDER BY rank, local_authority
