from datetime import datetime, timedelta

from runs import train_run_cancelled

DISRUPTION_RATE = 0.05          # share of train runs with a big delay that carries on to later stops
DISRUPTION_MINUTES = (30, 300)  # size of that extra delay, in minutes


def load_timetable(conn):
    """timetable[train] = [(stop_sequence, station_code, scheduled_time, day_offset, avg_delay_min), ...]
    scheduled_time is the arrival time, or the departure time at the first stop."""
    timetable = {}
    for train, seq, code, arrival, departure, day, avg in conn.execute(
        "SELECT train_number, stop_sequence, station_code, arrival_time, departure_time, "
        "day_offset, avg_delay_min FROM reference.train_stops "
        "ORDER BY train_number, stop_sequence"
    ):
        timetable.setdefault(train, []).append((seq, code, arrival or departure, day, avg))
    return timetable


def make_run(rng, train, run_date, stops, batch_id):
    """One train on one date -> one clean row per stop."""
    cancelled = train_run_cancelled(train, run_date)
    known = [s[4] for s in stops if s[4] is not None]
    fallback = round(sum(known) / len(known)) if known else 5  # for stops with no average

    disruption_from, extra = None, 0
    if not cancelled and rng.random() < DISRUPTION_RATE:
        disruption_from = rng.randrange(len(stops))
        extra = rng.randint(*DISRUPTION_MINUTES)

    rows = []
    for index, (seq, code, scheduled, day_offset, avg) in enumerate(stops):
        scheduled_at = datetime.combine(run_date, scheduled) + timedelta(days=day_offset)
        if cancelled:
            actual_at, delay = None, None
        else:
            mean = avg if avg is not None else fallback
            delay = max(-3, round(rng.gauss(mean, max(2, mean * 0.5))))
            if disruption_from is not None and index >= disruption_from:
                delay += extra
            actual_at = scheduled_at + timedelta(minutes=delay)
        rows.append({
            "batch_id": batch_id,
            "train_number": train,
            "run_date": run_date,
            "stop_sequence": seq,
            "station_code": code,
            "scheduled_at": scheduled_at,
            "actual_at": actual_at,
            "delay_min": delay,
            "status": "CANCELLED" if cancelled else "RAN",
        })
    return rows

if __name__ == "__main__":
    import random
    from datetime import date

    from reference_data import get_connection

    with get_connection() as conn:
        timetable = load_timetable(conn)

    rng = random.Random(1)
    today = date.today()
    rows = []
    for days_ago in range(90, 0, -1):
        for train in sorted(timetable):
            rows.extend(make_run(rng, train, today - timedelta(days=days_ago), timetable[train], "test"))

    ran = [r for r in rows if r["status"] == "RAN"]
    crossings = [r for r in ran if r["actual_at"].date() > r["scheduled_at"].date()]
    print(f"{len(rows)} rows, {len(rows) - len(ran)} in cancelled runs")
    print(f"Delay range: {min(r['delay_min'] for r in ran)} to {max(r['delay_min'] for r in ran)} minutes")
    print(f"Midnight crossings: {len(crossings)}")
    for r in rows[:3]:
        print(r)