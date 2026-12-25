import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "reference" / "seats.csv"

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
        cur = conn.execute(
            "INSERT INTO reference.seats "
            "(coach_type, seat_number, seat_position) "
            "VALUES (%s, %s, %s) ON CONFLICT (coach_type, seat_number) DO NOTHING",
            (
                row.coach_type.strip(),
                int(row.seat_number),
                row.seat_position.strip(),
            ),
        )
        inserted += cur.rowcount

print(f"Read {len(df)} rows, inserted {inserted}, skipped {len(df) - inserted}")