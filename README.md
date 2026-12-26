# Testing TV Crime Claims with Spark SQL

**Do three claims from a 2018 ITV documentary hold up against 65 million police records?**

The claims come from *Ross Kemp and the Armed Police*. I tested them on street-level crime data for England, Wales and Northern Ireland from December 2010 to May 2021, using Spark SQL for the data work and Python for the statistics.

This began as MSc Data Science coursework at Northumbria University. I later re-checked it, found errors in my original analysis, and rebuilt it.

## Findings

| Claim | Verdict | Evidence |
|---|---|---|
| Burglary is continuously increasing | **False** | It fell in 8 of 9 full years, and was down 22% from 2011 to 2019, before the pandemic |
| Liverpool has the most firearms incidents per head | **Not supported** | On the closest available measure, Liverpool ranks 19th of 244 large local authorities |
| Firearms crime is closely linked to drugs offences | **Weak link** | Correlation is 0.39, but only 0.14 after allowing for population and other crime |

![Burglary by year](figures/burglary.png)

![Weapon rates by local authority](figures/weapon_rates.png)

![Weapons and drugs correlation](figures/weapons_drugs.png)

**A note on firearms:** the public data has no firearms category. Following the coursework brief, I used possession of weapons offences where the offender was sent to prison. That includes knives, so it is only a rough stand-in.

## SQL

Each step is its own file in [`sql/`](sql):

| File | What it does |
|---|---|
| `01_crimes.sql` | Cleans and types 65,078,250 raw rows |
| `02_areas.sql` | Gets each area's local authority and population |
| `03_data_quality.sql` | Checks which months and locations each police force reported |
| `04_burglary_monthly.sql` | Monthly burglary counts |
| `05_burglary_yearly.sql` | Year-on-year change with `LAG`, for complete years only |
| `06_weapon_rates.sql` | Rates per 100,000 residents, with CTEs, a `LEFT JOIN` and `RANK` |
| `07_lsoa_crime_mix.sql` | One row for each of 34,753 small areas, including those with no incidents |

Splitting the single gzip file first lets Spark read it on every core. The full pipeline then ran in 55 seconds on a 4-core machine with 4 GB of memory. The split itself took about 2 minutes.

## What I corrected

| Original coursework | Problem | Fix |
|---|---|---|
| Burglary down 82% from 2011 to 2021 | 2021 only had 5 months of data | Compare full years only |
| All police forces in the burglary trend | Greater Manchester stopped reporting after June 2019 | Leave it out of every year |
| Liverpool 3rd of 8 cities, at 13.97 per 10,000 | Only counted residents of areas that had an incident | Start from the population table and compare all large authorities |
| Any outcome containing "prison" | Included suspended sentences | Match "Offender sent to prison" only |
| Weapons and drugs link rated moderate | Crimes with no location were treated as one area, and busy areas have more of every crime | Remove them, and control for population and other crime |

## Limitations

- Prison outcomes are only recorded for weapon offences from May 2013 to May 2019, with gaps in 2018.
- Outcome recording varies a lot between police forces, which affects the ranking.
- Among large authorities, only Westminster, Derby, Norwich and Nottingham are clearly above Liverpool. The gaps for the others could be chance.
- Rates use 2011 Census residents, so places with many visitors, such as Westminster, look higher.
- The area-level link doesn't show that the same people commit both offences.
- Rates cover England and Wales only. Northern Ireland's records have no small-area codes, and Scotland isn't in the data.

## Run it

**Statistics and charts**, using the saved results:

```bash
pip install -r requirements.txt
python analysis.py
```

**Full pipeline**, which needs Java 11 or 17, about 8 GB of free disk space, and these files in `data/`:

- `all_crimes21_hdr.txt.gz`: street-level crime data, originally from [data.police.uk](https://data.police.uk)
- `LSOA_pop_v2.csv`: 2011 Census population by LSOA, originally from the Office for National Statistics

```bash
python split_raw.py --data data   # optional, but much faster
python pipeline.py --data data
python analysis.py
```

Both source files were supplied with the coursework as single prepared files. They are too large to include here.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## Author

**Tejan Kumar Parida**, MSc Data Science · [LinkedIn](https://www.linkedin.com/in/tejanparida) · [GitHub](https://github.com/paridatejan)
