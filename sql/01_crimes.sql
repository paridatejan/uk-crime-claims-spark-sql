-- Typed, trimmed view of the raw street-level crime file.
-- Rows with no location are kept: they still count towards national trends.
SELECT
    to_date(concat(`Month`, '-01'))              AS month,
    CAST(substring(`Month`, 1, 4) AS INT)        AS year,
    `Reported by`                                AS force,
    NULLIF(trim(`LSOA code`), '')                AS lsoa_code,
    `Crime type`                                 AS crime_type,
    NULLIF(trim(`Last outcome category`), '')    AS outcome
FROM raw_crimes
WHERE `Crime type` IS NOT NULL
