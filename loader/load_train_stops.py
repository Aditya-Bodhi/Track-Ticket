import os
import re
from datetime import time
from decimal import Decimal
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

load_dotenv()

TIMETABLE_DIR = Path(__file__).resolve().parent.parent / "data" / "reference" / "timetables"


def parse_time(value):
    """'07:00' or '15:27:00' -> time. 'Start', 'End', '-' or empty -> None."""
    match = re.fullmatch(r"(\d{1,2}):(\d{2})(?::(\d{2}))?", value.strip())
    if not match:
        return None
    return time(int(match.group(1)), int(match.group(2)))


def parse_distance(value):
    """'9.0 km' -> Decimal('9.0')."""
    match = re.search(r"\d+(?:\.\d+)?", value)
    if not match:
        raise ValueError(f"Cannot read distance: {value!r}")
    return Decimal(match.group())


def parse_delay(value):
    """'05 Min' -> 5. '-' or empty -> None."""
    match = re.search(r"\d+", value)
    return int(match.group()) if match else None


total_read = 0
total_inserted = 0

with psycopg.connect(
    host=os.getenv("POSTGRES_HOST"),
    port=os.getenv("POSTGRES_PORT"),
    dbname=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
) as conn:
    for path in sorted(TIMETABLE_DIR.glob("*.csv")):
        name_match = re.fullmatch(r"(\d+)[ _](.+)\.csv", path.name)
        if not name_match:
            print(f"Skipped (unexpected file name): {path.name}")
            continue
        train_number = name_match.group(1)

        df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
        df.columns = df.columns.str.strip()
        df = df[df["Station Code"].str.strip() != ""]

        inserted = 0
        
        for sequence, (_, r) in enumerate(df.iterrows(), start=1):
            cur = conn.execute(
                "INSERT INTO reference.train_stops "
                "(train_number, stop_sequence, station_code, arrival_time, "
                "departure_time, day_offset, distance_km, avg_delay_min) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                (
                    train_number,
                    sequence,
                    r["Station Code"].strip(),
                    parse_time(r["Arrives"]),
                    parse_time(r["Departs"]),
                    int(r["Day"]) - 1,
                    parse_distance(r["Distance"]),
                    parse_delay(r["Avg. Delay"]),
                ),
            )
            inserted += cur.rowcount

        print(f"{train_number}: read {len(df)} rows, inserted {inserted}")
        total_read += len(df)
        total_inserted += inserted

print(f"Total: read {total_read} rows, inserted {total_inserted}, skipped {total_read - total_inserted}")