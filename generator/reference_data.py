import os

import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST"),
        port=os.getenv("POSTGRES_PORT"),
        dbname=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def load_reference(conn):
    """Read stops, bookable coaches and seats from the reference tables."""
    # stops[train_number] = [(stop_sequence, station_code, distance_km), ...] in route order
    stops = {}
    for train, seq, code, dist in conn.execute(
        "SELECT train_number, stop_sequence, station_code, distance_km "
        "FROM reference.train_stops ORDER BY train_number, stop_sequence"
    ):
        stops.setdefault(train, []).append((seq, code, dist))

    # seats_by_type[coach_type] = [seat_number, ...]
    seats_by_type = {}
    for coach_type, seat in conn.execute(
        "SELECT coach_type, seat_number FROM reference.seats "
        "ORDER BY coach_type, seat_number"
    ):
        seats_by_type.setdefault(coach_type, []).append(seat)

    # coaches[train_number] = [(coach_label, coach_type), ...] for bookable coaches only
    coaches = {}
    for train, label, coach_type in conn.execute(
        "SELECT cp.train_number, cp.coach_label, cp.coach_type "
        "FROM reference.coach_positions cp "
        "JOIN reference.coach_types ct ON ct.coach_type = cp.coach_type "
        "WHERE ct.bookable ORDER BY cp.train_number, cp.position"
    ):
        coaches.setdefault(train, []).append((label, coach_type))

    return stops, coaches, seats_by_type

def load_unreserved_trains(conn):
    """Trains that have a General (unreserved) coach."""
    rows = conn.execute(
        "SELECT DISTINCT train_number FROM reference.coach_positions "
        "WHERE coach_type = 'General'"
    )
    return {r[0] for r in rows}

if __name__ == "__main__":
    with get_connection() as conn:
        stops, coaches, seats_by_type = load_reference(conn)

    print(f"Trains with stops: {len(stops)}")
    for train in sorted(stops):
        n_seats = sum(len(seats_by_type[t]) for _, t in coaches.get(train, []))
        print(
            f"{train}: {len(stops[train])} stops, "
            f"{len(coaches.get(train, []))} bookable coaches, {n_seats} seats"
        )