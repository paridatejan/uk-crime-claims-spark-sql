"""Optional speed-up: split the single gzip into parts that Spark can read in parallel.

    python split_raw.py --data data

A gzip file can only be read from start to finish by one task. Parts of the same
data can be read by every core at once.
"""
import argparse
from pathlib import Path

import duckdb

parser = argparse.ArgumentParser()
parser.add_argument("--data", type=Path, default=Path("data"))
parser.add_argument("--out", type=Path, default=Path("work/crimes_parts"))
args = parser.parse_args()

if args.out.exists():
    raise SystemExit(f"{args.out} already exists. Delete it first to split again.")
args.out.parent.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()
con.execute("SET preserve_insertion_order = false")
con.execute(f"""
    COPY (SELECT * FROM read_csv('{args.data / "all_crimes21_hdr.txt.gz"}', header = true, all_varchar = true,
                                   delim = ',', quote = '"', escape = '"'))
    TO '{args.out}' (FORMAT csv, HEADER, COMPRESSION gzip, FILE_EXTENSION 'csv.gz', PER_THREAD_OUTPUT, FILE_SIZE_BYTES '700MB')
""")
print(len(list(args.out.glob("*.csv.gz"))), "parts written to", args.out)
