"""Run the SQL files in order on Spark and save each result as a CSV.

    python pipeline.py --data data

The data folder needs all_crimes21_hdr.txt.gz and LSOA_pop_v2.csv. If split_raw.py
has been run, the parts it wrote are used instead of the single gzip file.
"""
import argparse
from pathlib import Path

from pyspark.sql import SparkSession

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def sql(name):
    return (ROOT / "sql" / f"{name}.sql").read_text(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--work", type=Path, default=ROOT / "work")
    parser.add_argument("--memory", default="4g")
    args = parser.parse_args()

    spark = (
        SparkSession.builder.appName("uk-crime-claims")
        .config("spark.driver.memory", args.memory)
        .config("spark.sql.shuffle.partitions", 16)
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("ERROR")

    parts = args.work / "crimes_parts"
    source = parts if parts.exists() else args.data / "all_crimes21_hdr.txt.gz"
    spark.read.csv(str(source), header=True).createOrReplaceTempView("raw_crimes")
    spark.read.csv(str(args.data / "LSOA_pop_v2.csv"), header=True).createOrReplaceTempView("raw_population")

    # CSV is slow to scan repeatedly, so it is read once and saved as Parquet.
    crimes_path = str(args.work / "crimes.parquet")
    if not (args.work / "crimes.parquet" / "_SUCCESS").exists():
        spark.sql(sql("01_crimes")).write.mode("overwrite").parquet(crimes_path)
    spark.read.parquet(crimes_path).createOrReplaceTempView("crimes")
    spark.sql(sql("02_areas")).createOrReplaceTempView("areas")

    # Fail early if the inputs are not what the queries expect.
    rows = spark.table("crimes").count()
    areas = spark.sql("SELECT COUNT(*) n, COUNT(DISTINCT lsoa_code) d, MIN(population) p FROM areas").first()
    assert rows > 0, "no crime rows loaded"
    assert areas.n == areas.d, "duplicate LSOA codes in the population file"
    assert areas.p > 0, "an LSOA has no population"
    print(f"{rows:,} crimes, {areas.n:,} LSOAs")

    RESULTS.mkdir(exist_ok=True)
    for name in ["03_data_quality", "04_burglary_monthly", "05_burglary_yearly",
                 "06_weapon_rates", "07_lsoa_crime_mix"]:
        result = spark.sql(sql(name))
        result.createOrReplaceTempView(name[3:])
        out = result.toPandas()
        out.to_csv(RESULTS / f"{name[3:]}.csv", index=False)
        print(f"{name}: {len(out):,} rows")
    spark.stop()


if __name__ == "__main__":
    main()
