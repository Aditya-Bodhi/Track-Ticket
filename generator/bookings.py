import random
from collections import Counter, defaultdict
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
UNRESERVED_SHARE = 0.15                     # share of tickets that are General, on trains that have one
UNRESERVED_RATE_PER_KM = Decimal("0.25")    # invented, not a real fare

PASSENGER_CANCEL_RATE = 0.10  # share of bookings cancelled by the passenger
TRAIN_CANCEL_RATE = 0.005     # share of train runs (one train on one date) cancelled


def segments_overlap(a_from, a_to, b_from, b_to):
    """Two journeys share track if their stop ranges overlap.
    Getting off at stop 5 and someone else boarding at stop 5 is NOT a clash."""
    return a_from < b_to and b_from < a_to


def times_overlap(a_start, a_end, b_start, b_end):
    """Active periods [start, end) overlap. end = datetime.max means still active."""
    return a_start < b_end and b_start < a_end


def has_conflict(occupied, key, from_seq, to_seq, start, end):
    return any(
        segments_overlap(from_seq, to_seq, c, d) and times_overlap(start, end, s, e)
        for c, d, s, e in occupied[key]
    )


def fmt(dt):
    return dt.isoformat(sep=" ", timespec="minutes")


def new_pnr(rng, used_pnrs):
    while True:
        pnr = "".join(rng.choices("0123456789", k=10))
        if pnr not in used_pnrs:
            used_pnrs.add(pnr)
            return pnr


def train_cancel_time(rng, cache, train, journey_date, now):
    """When was this train run cancelled? None if it runs normally.
    Decided once per (train, date) and remembered."""
    key = (train, journey_date)
    if key not in cache:
        cancel_at = None
        if rng.random() < TRAIN_CANCEL_RATE:
            journey_start = datetime.combine(journey_date, time(0, 0))
            candidate = journey_start - timedelta(hours=rng.randint(6, 72))
            if candidate <= now:  # a future cancellation has not happened yet
                cancel_at = candidate
        cache[key] = cancel_at
    return cache[key]

def make_unreserved_booking(rng, journey_date, route, used_pnrs, now):
    """General ticket: no coach, no seat, no capacity limit, bought on the day of travel."""
    i = rng.randrange(len(route) - 1)
    j = rng.randrange(i + 1, len(route))
    journey_start = datetime.combine(journey_date, time(0, 0))
    latest = min(journey_start + timedelta(hours=23, minutes=59), now)
    span = max(int((latest - journey_start).total_seconds() // 60), 0)
    booked_at = journey_start + timedelta(minutes=rng.randint(0, span))
    distance = route[j][2] - route[i][2]
    fare = max((distance * UNRESERVED_RATE_PER_KM).quantize(Decimal("1")), Decimal("5"))
    return {
        "pnr": new_pnr(rng, used_pnrs),
        "train_number": None,  # filled in by the caller
        "journey_date": journey_date.isoformat(),
        "boarding_station": route[i][1],
        "destination_station": route[j][1],
        "coach": None,
        "seat": None,
        "fare": fare,
        "status": "CONFIRMED",
        "booked_at": fmt(booked_at),
        "cancelled_at": None,
        "ticket_class": "UNRESERVED",
        "from_seq": route[i][0],
        "to_seq": route[j][0],
    }

def make_booking(rng, journey_date, stops, coaches, seats_by_type, occupied,
                 used_pnrs, run_cancels, now, unreserved_trains=frozenset(),
                 max_attempts=30):
    """Return one booking, or None if no free seat was found in max_attempts tries."""
    train = rng.choice(sorted(stops))
    route = stops[train]  # [(stop_sequence, station_code, distance_km), ...]
    run_cancel = train_cancel_time(rng, run_cancels, train, journey_date, now)
    journey_start = datetime.combine(journey_date, time(0, 0))

    if (train in unreserved_trains and run_cancel is None
            and journey_date <= now.date() and rng.random() < UNRESERVED_SHARE):
        booking = make_unreserved_booking(rng, journey_date, route, used_pnrs, now)
        booking["train_number"] = train
        return booking

    for _ in range(max_attempts):
        coach_label, coach_type = rng.choice(coaches[train])
        seat = rng.choice(seats_by_type[coach_type])
        i = rng.randrange(len(route) - 1)
        j = rng.randrange(i + 1, len(route))
        from_seq, to_seq = route[i][0], route[j][0]

        # booked between 30 days before the journey and 2 hours before it (never in the future)
        earliest = journey_start - timedelta(days=30)
        latest = min(journey_start - timedelta(hours=2), now)
        span = int((latest - earliest).total_seconds() // 60)
        booked_at = earliest + timedelta(minutes=rng.randint(0, span))

        if run_cancel is not None and booked_at >= run_cancel:
            continue  # nobody can book a train that is already cancelled

        if run_cancel is not None:
            status, cancelled_at = "TRAIN_CANCELLED", run_cancel
        else:
            status, cancelled_at = "CONFIRMED", None
            if rng.random() < PASSENGER_CANCEL_RATE:
                lower = booked_at + timedelta(minutes=5)
                upper = min(journey_start - timedelta(hours=1), now)
                if upper > lower:
                    span = int((upper - lower).total_seconds() // 60)
                    cancelled_at = lower + timedelta(minutes=rng.randint(0, span))
                    status = "CANCELLED"

        end = cancelled_at if cancelled_at else datetime.max
        key = (train, journey_date.isoformat(), coach_label, seat)
        if has_conflict(occupied, key, from_seq, to_seq, booked_at, end):
            continue
        occupied[key].append((from_seq, to_seq, booked_at, end))

        distance = route[j][2] - route[i][2]
        rate = RATE_PER_KM.get(coach_type, Decimal("1.00"))
        fare = (distance * rate + RESERVATION_FEE).quantize(Decimal("1"))

        return {
            "pnr": new_pnr(rng, used_pnrs),
            "train_number": train,
            "journey_date": journey_date.isoformat(),
            "boarding_station": route[i][1],
            "destination_station": route[j][1],
            "coach": coach_label,
            "seat": seat,
            "fare": fare,
            "status": status,
            "booked_at": fmt(booked_at),
            "cancelled_at": fmt(cancelled_at) if cancelled_at else None,
            "ticket_class": "RESERVED",
            # internal fields, not written to the raw table
            "from_seq": from_seq,
            "to_seq": to_seq,
        }
    return None


def find_overlaps(bookings):
    """Independent check. Two bookings clash if they share a seat, share at least
    one leg between stops, and were both active at the same time."""
    groups = defaultdict(list)
    for b in bookings:
        if b.get("ticket_class") == "UNRESERVED":
            continue  # General tickets have no seat, so they can never clash
        groups[(b["train_number"], b["journey_date"], b["coach"], b["seat"])].append(b)

    def active_range(b):
        start = datetime.fromisoformat(b["booked_at"])
        end = datetime.fromisoformat(b["cancelled_at"]) if b["cancelled_at"] else datetime.max
        return start, end

    problems = []
    for group in groups.values():
        for x in range(len(group)):
            for y in range(x + 1, len(group)):
                legs_a = set(range(group[x]["from_seq"], group[x]["to_seq"]))
                legs_b = set(range(group[y]["from_seq"], group[y]["to_seq"]))
                a_start, a_end = active_range(group[x])
                b_start, b_end = active_range(group[y])
                if legs_a & legs_b and a_start < b_end and b_start < a_end:
                    problems.append((group[x]["pnr"], group[y]["pnr"]))
    return problems


if __name__ == "__main__":
    with get_connection() as conn:
        stops, coaches, seats_by_type = load_reference(conn)

    rng = random.Random(42)  # fixed seed: same result every run
    occupied = defaultdict(list)
    used_pnrs = set()
    run_cancels = {}
    today = date.today()
    now = datetime.now()

    bookings, failed = [], 0
    for _ in range(20000):
        journey_date = today + timedelta(days=rng.randint(-30, 30))
        booking = make_booking(
            rng, journey_date, stops, coaches, seats_by_type,
            occupied, used_pnrs, run_cancels, now,
        )
        if booking is None:
            failed += 1
        else:
            bookings.append(booking)

    seat_groups = Counter(
        (b["train_number"], b["journey_date"], b["coach"], b["seat"]) for b in bookings
    )
    print(f"Created {len(bookings)} bookings, {failed} could not find a free seat")
    print(f"Status counts: {dict(Counter(b['status'] for b in bookings))}")
    print(f"Cancelled train runs: {sum(1 for v in run_cancels.values() if v is not None)}")
    print(f"Seats booked more than once (different legs or times): "
          f"{sum(1 for n in seat_groups.values() if n > 1)}")
    print(f"Overlapping bookings found: {len(find_overlaps(bookings))}")
    for b in bookings[:3]:
        print(b)