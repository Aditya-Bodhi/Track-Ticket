import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "reference" / "coach_types.csv"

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
        description = row.description.strip() if pd.notna(row.description) else None
        seats = int(row.seats_per_coach)
        bookable = row.bookable.strip().lower() == "true"
        cur = conn.execute(
            "INSERT INTO reference.coach_types "
            "(coach_type, description, seats_per_coach, bookable) "
            "VALUES (%s, %s, %s, %s) ON CONFLICT (coach_type) DO NOTHING",
            (row.coach_type, description, seats, bookable),
        )
        inserted += cur.rowcount

print(f"Read {len(df)} rows, inserted {inserted}, skipped {len(df) - inserted}")