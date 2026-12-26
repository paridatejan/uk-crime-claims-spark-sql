-- One row per small area (LSOA) with its 2011 Census population.
-- 'Liverpool 024A' belongs to the local authority 'Liverpool'.
SELECT
    `geography code`                                              AS lsoa_code,
    regexp_replace(`geography`, ' [0-9]{3}[A-Z]$', '')            AS local_authority,
    CAST(`Variable: All usual residents; measures: Value` AS INT) AS population
FROM raw_population
