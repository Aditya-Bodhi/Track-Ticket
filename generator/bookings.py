import random
from collections import defaultdict
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from reference_data import get_connection, load_reference

# Invented fare rates (rupees per km) by coach type. These are NOT real IRCTC fares.
RATE_PER_KM = {
    "Chair Car": Decimal("0.60"),
    "AC Chair Car": Decimal("1.50"),
    "Vistadome": Decimal("2.00"),
}
RESERVATION_FEE = Decimal("40")


def segments_overlap(a_from, a_to, b_from, b_to):
    """Two journeys clash if their stop ranges overlap.
    One passenger getting off at stop 5 and another boarding at stop 5 is NOT a clash."""
    return a_from < b_to and b_from < a_to


def is_free(occupied, key, from_seq, to_seq):
    return all(not segments_overlap(from_seq, to_seq, c, d) for c, d in occupied[key])


def new_pnr(rng, used_pnrs):
    while True:
        pnr = "".join(rng.choices("0123456789", k=10))
        if pnr not in used_pnrs:
            used_pnrs.add(pnr)
            return pnr


def make_booking(rng, journey_date, stops, coaches, seats_by_type, occupied,
                 used_pnrs, now, max_attempts=30):
    """Return one booking, or None if no free seat was found in max_attempts tries."""
    train = rng.choice(sorted(stops))
    route = stops[train]  # [(stop_sequence, station_code, distance_km), ...]

    for _ in range(max_attempts):
        coach_label, coach_type = rng.choice(coaches[train])
        seat = rng.choice(seats_by_type[coach_type])
        i = rng.randrange(len(route) - 1)
        j = rng.randrange(i + 1, len(route))
        from_seq, to_seq = route[i][0], route[j][0]

        key = (train, journey_date.isoformat(), coach_label, seat)
        if not is_free(occupied, key, from_seq, to_seq):
            continue
        occupied[key].append((from_seq, to_seq))

        distance = route[j][2] - route[i][2]
        rate = RATE_PER_KM.get(coach_type, Decimal("1.00"))
        fare = (distance * rate + RESERVATION_FEE).quantize(Decimal("1"))
        journey_start = datetime.combine(journey_date, time(0, 0))
        earliest = journey_start - timedelta(days=30)
        latest = min(journey_start - timedelta(hours=2), now)
        span_minutes = int((latest - earliest).total_seconds() // 60)
        booked_at = earliest + timedelta(minutes=rng.randint(0, span_minutes))

        return {
            "pnr": new_pnr(rng, used_pnrs),
            "train_number": train,
            "journey_date": journey_date.isoformat(),
            "boarding_station": route[i][1],
            "destination_station": route[j][1],
            "coach": coach_label,
            "seat": seat,
            "fare": fare,
            "status": "CONFIRMED",
            "booked_at": booked_at.isoformat(sep=" ", timespec="minutes"),
            "cancelled_at": None,
            # internal fields, not written to the raw table
            "from_seq": from_seq,
            "to_seq": to_seq,
        }
    return None


def find_overlaps(bookings):
    """Check done a different way: each booking occupies a set of legs between stops.
    Returns pairs of active bookings that share a seat and at least one leg."""
    groups = defaultdict(list)
    for b in bookings:
        if b["status"] != "CANCELLED":
            groups[(b["train_number"], b["journey_date"], b["coach"], b["seat"])].append(b)

    problems = []
    for group in groups.values():
        for x in range(len(group)):
            for y in range(x + 1, len(group)):
                legs_a = set(range(group[x]["from_seq"], group[x]["to_seq"]))
                legs_b = set(range(group[y]["from_seq"], group[y]["to_seq"]))
                if legs_a & legs_b:
                    problems.append((group[x]["pnr"], group[y]["pnr"]))
    return problems


if __name__ == "__main__":
    with get_connection() as conn:
        stops, coaches, seats_by_type = load_reference(conn)

    rng = random.Random(42)  # fixed seed: same result every run
    occupied = defaultdict(list)
    used_pnrs = set()
    today = date.today()
    now = datetime.now()

    bookings, failed = [], 0
    for _ in range(5000):
        journey_date = today + timedelta(days=rng.randint(1, 30))
        booking = make_booking(
            rng, journey_date, stops, coaches, seats_by_type, occupied, used_pnrs, now
        )
        if booking is None:
            failed += 1
        else:
            bookings.append(booking)

    print(f"Created {len(bookings)} bookings, {failed} could not find a free seat")
    print(f"Overlapping bookings found: {len(find_overlaps(bookings))}")
    for b in bookings[:3]:
        print(b)