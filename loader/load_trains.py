import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "reference" / "trains.csv"

df = pd.read_csv(CSV_PATH, dtype=str)

inserted = 0

with psycopg.connect(
    host=os.getenv("POSTGRES_HOST"),
    port=os.getenv("POSTGRES_PORT"),
    dbname=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
) as conn:
    for row in df.itertuples(index=False):
        paired = row.paired_train_number if pd.notna(row.paired_train_number) else None
        cur = conn.execute(
            "INSERT INTO reference.trains "
            "(train_number, train_name, direction, paired_train_number) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT (train_number) DO NOTHING",
            (row.train_number, row.train_name, row.direction, paired),
        )
        inserted += cur.rowcount

print(f"Read {len(df)} rows, inserted {inserted}, skipped {len(df) - inserted}")