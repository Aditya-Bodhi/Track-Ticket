import argparse
import random
from collections import Counter
from datetime import date, datetime, timedelta

from mess_running import build_raw
from reference_data import get_connection
from running_status import load_timetable, make_run

RAW_COLUMNS = ["train_number", "run_date", "station", "scheduled_time",
               "actual_time", "delay", "status", "batch_id"]

parser = argparse.ArgumentParser(description="Generate running status and write it to raw.running_status")
parser.add_argument("--days", type=int, default=90, help="how many past days to generate")
parser.add_argument("--seed", type=int, default=None, help="fixed seed for repeatable output")
args = parser.parse_args()

now = datetime.now()
batch_id = now.strftime("%Y%m%d%H%M%S")
rng = random.Random(args.seed)
today = date.today()

with get_connection() as conn:
    timetable = load_timetable(conn)

    clean_rows = []
    for days_ago in range(args.days, 0, -1):
        run_date = today - timedelta(days=days_ago)
        for train in sorted(timetable):
            clean_rows.extend(make_run(rng, train, run_date, timetable[train], batch_id))

    raw_rows, log = build_raw(clean_rows, rng)

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO quality.clean_running_status "
            "(batch_id, train_number, run_date, stop_sequence, station_code, "
            "scheduled_at, actual_at, delay_min, status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            [
                (c["batch_id"], c["train_number"], c["run_date"], c["stop_sequence"],
                 c["station_code"], c["scheduled_at"], c["actual_at"], c["delay_min"],
                 c["status"])
                for c in clean_rows
            ],
        )
        cur.executemany(
            f"INSERT INTO raw.running_status ({', '.join(RAW_COLUMNS)}) "
            f"VALUES ({', '.join(['%s'] * len(RAW_COLUMNS))})",
            [tuple(r[col] for col in RAW_COLUMNS) for r in raw_rows],
        )
        cur.executemany(
            "INSERT INTO quality.running_injection_log "
            "(batch_id, train_number, run_date, station, problem_type, detail) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            [(batch_id, *entry) for entry in log],
        )

cancelled_runs = {(c["train_number"], c["run_date"]) for c in clean_rows if c["status"] == "CANCELLED"}
print(f"Batch {batch_id}: {len(clean_rows)} clean rows, {len(raw_rows)} raw rows written")
print(f"Cancelled train runs: {len(cancelled_runs)}")
print(f"Problems: {dict(Counter(entry[3] for entry in log))}")