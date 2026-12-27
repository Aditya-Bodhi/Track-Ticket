import argparse
import random
from collections import defaultdict
from datetime import date, datetime, timedelta

from bookings import find_overlaps, make_booking
from reference_data import get_connection, load_reference

parser = argparse.ArgumentParser(description="Generate bookings and write them to raw.bookings")
parser.add_argument("--count", type=int, default=5000, help="how many bookings to try to create")
parser.add_argument("--seed", type=int, default=None, help="fixed seed for repeatable output")
args = parser.parse_args()

now = datetime.now()
batch_id = now.strftime("%Y%m%d%H%M%S")
rng = random.Random(args.seed)

with get_connection() as conn:
    stops, coaches, seats_by_type = load_reference(conn)

    occupied = defaultdict(list)
    used_pnrs = set()
    run_cancels = {}
    today = date.today()

    bookings, failed = [], 0
    for _ in range(args.count):
        journey_date = today + timedelta(days=rng.randint(-30, 30))
        booking = make_booking(
            rng, journey_date, stops, coaches, seats_by_type,
            occupied, used_pnrs, run_cancels, now,
        )
        if booking is None:
            failed += 1
        else:
            bookings.append(booking)

    overlaps = find_overlaps(bookings)
    if overlaps:
        raise SystemExit(f"Stopped: {len(overlaps)} overlapping bookings found, nothing was written")

    rows = [
        (
            b["pnr"],
            b["train_number"],
            b["journey_date"],
            b["boarding_station"],
            b["destination_station"],
            b["coach"],
            str(b["seat"]),
            str(b["fare"]),
            b["status"],
            b["booked_at"],
            b["cancelled_at"],
            batch_id,
        )
        for b in bookings
    ]

    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO raw.bookings "
            "(pnr, train_number, journey_date, boarding_station, destination_station, "
            "coach, seat, fare, status, booked_at, cancelled_at, batch_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            rows,
        )

print(f"Batch {batch_id}: wrote {len(rows)} bookings to raw.bookings ({failed} could not find a free seat)")