-- One row for every LSOA, including those with zero incidents.
-- Limited to the months when weapon offences had prison outcomes recorded.
WITH counts AS (
    SELECT
        lsoa_code,
        COUNT_IF(crime_type = 'Possession of weapons'
                 AND outcome = 'Offender sent to prison')               AS weapon_prison,
        COUNT_IF(crime_type = 'Drugs')                                  AS drugs,
        COUNT_IF(crime_type NOT IN ('Drugs', 'Possession of weapons'))  AS other_crime
    FROM crimes
    WHERE lsoa_code IS NOT NULL
      AND month BETWEEN DATE '2013-05-01' AND DATE '2019-05-01'
    GROUP BY lsoa_code
)
SELECT
    a.lsoa_code,
    a.population,
    COALESCE(c.weapon_prison, 0) AS weapon_prison,
    COALESCE(c.drugs, 0)         AS drugs,
    COALESCE(c.other_crime, 0)   AS other_crime
FROM areas a
LEFT JOIN counts c ON c.lsoa_code = a.lsoa_code
ORDER BY a.lsoa_code
