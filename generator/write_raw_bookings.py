import argparse
import random
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from bookings import find_overlaps, make_booking
from mess import inject_all, load_aliases
from reference_data import get_connection, load_reference, load_unreserved_trains

RAW_COLUMNS = [
    "pnr", "train_number", "journey_date", "boarding_station", "destination_station",
    "coach", "seat", "fare", "status", "booked_at", "cancelled_at", "ticket_class",
    "batch_id",
]

parser = argparse.ArgumentParser(description="Generate bookings and write them to raw.bookings")
parser.add_argument("--count", type=int, default=5000, help="how many bookings to try to create")
parser.add_argument("--seed", type=int, default=None, help="fixed seed for repeatable output")
args = parser.parse_args()

now = datetime.now()
batch_id = now.strftime("%Y%m%d%H%M%S")
rng = random.Random(args.seed)

with get_connection() as conn:
    stops, coaches, seats_by_type = load_reference(conn)
    unreserved_trains = load_unreserved_trains(conn)
    aliases = load_aliases(conn)

    occupied = defaultdict(list)
    used_pnrs = set()
    run_cancels = {}
    today = date.today()

    bookings, failed = [], 0
    for _ in range(args.count):
        journey_date = today + timedelta(days=rng.randint(-30, 30))
        booking = make_booking(
            rng, journey_date, stops, coaches, seats_by_type,
            occupied, used_pnrs, run_cancels, now, unreserved_trains,
        )
        if booking is None:
            failed += 1
        else:
            bookings.append(booking)

    overlaps = find_overlaps(bookings)
    if overlaps:
        raise SystemExit(f"Stopped: {len(overlaps)} overlapping bookings found, nothing was written")

    # 1. The answer key: correct bookings with proper types
    clean_rows = [
        (
            batch_id, b["pnr"], b["train_number"], b["journey_date"],
            b["boarding_station"], b["destination_station"], b["coach"],
            b["seat"], b["fare"], b["status"], b["booked_at"], b["cancelled_at"],
            b["ticket_class"],
        )
        for b in bookings
    ]

    # 2. The raw rows: everything as text, then damaged on purpose
    raw_dicts = [
        {
            "pnr": b["pnr"],
            "train_number": b["train_number"],
            "journey_date": b["journey_date"],
            "boarding_station": b["boarding_station"],
            "destination_station": b["destination_station"],
            "coach": b["coach"],
            "seat": str(b["seat"]) if b["seat"] is not None else None,
            "fare": str(b["fare"]),
            "status": b["status"],
            "booked_at": b["booked_at"],
            "cancelled_at": b["cancelled_at"],
            "ticket_class": b["ticket_class"],
            "batch_id": batch_id,
        }
        for b in bookings
    ]
    raw_dicts.sort(key=lambda r: r["booked_at"])  # events arrive in time order, until we break it
    messy_rows, log = inject_all(raw_dicts, rng, aliases)

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO quality.clean_bookings "
            "(batch_id, pnr, train_number, journey_date, boarding_station, "
            "destination_station, coach, seat, fare, status, booked_at, cancelled_at, "
            "ticket_class) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            clean_rows,
        )
        cur.executemany(
            f"INSERT INTO raw.bookings ({', '.join(RAW_COLUMNS)}) "
            f"VALUES ({', '.join(['%s'] * len(RAW_COLUMNS))})",
            [tuple(r[c] for c in RAW_COLUMNS) for r in messy_rows],
        )
        cur.executemany(
            "INSERT INTO quality.injection_log (batch_id, pnr, problem_type, detail) "
            "VALUES (%s, %s, %s, %s)",
            [(batch_id, pnr, problem, detail) for pnr, problem, detail in log],
        )

print(f"Batch {batch_id}: {len(clean_rows)} clean bookings, {len(messy_rows)} raw rows written")
print(f"Ticket classes: {dict(Counter(b['ticket_class'] for b in bookings))}")
print(f"Problems injected: {dict(Counter(problem for _, problem, _ in log))}")
print(f"({failed} bookings could not find a free seat)")