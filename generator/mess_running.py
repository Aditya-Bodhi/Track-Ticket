from datetime import datetime

# Share of rows hit by each problem.
RATES = {
    "delay_text_format": 0.30,
    "mixed_time_format": 0.08,
}


def delay_text(rng, delay):
    """Write a delay in minutes the way different feeds do: RT, 15 min, +15 ..."""
    if delay == 0:
        return rng.choice(["RT", "RT", "0 min"])
    return rng.choice([f"{delay} min", f"{delay} mins", f"{delay:+d}"])


def reformat_time(rng, hhmm):
    """'07:11' -> '07:11:00' or '07:11 AM'."""
    parsed = datetime.strptime(hhmm, "%H:%M")
    return parsed.strftime(rng.choice(["%H:%M:%S", "%I:%M %p"]))


def build_raw(clean_rows, rng):
    """Clean rows -> (raw rows, log). Raw keeps only the time of day (no date),
    so a delay that crosses midnight loses its date. That is the midnight_crossing problem."""
    raw, log = [], []
    for c in clean_rows:
        key = (c["train_number"], c["run_date"].isoformat(), c["station_code"])
        scheduled = c["scheduled_at"].strftime("%H:%M")
        actual = c["actual_at"].strftime("%H:%M") if c["actual_at"] else None
        delay = str(c["delay_min"]) if c["delay_min"] is not None else None

        if c["actual_at"] and c["actual_at"].date() > c["scheduled_at"].date():
            log.append((*key, "midnight_crossing",
                        f"scheduled {scheduled}, actual {actual} on the next day"))

        if delay is not None and rng.random() < RATES["delay_text_format"]:
            new_delay = delay_text(rng, c["delay_min"])
            log.append((*key, "delay_text_format", f"delay: {delay} -> {new_delay}"))
            delay = new_delay

        if rng.random() < RATES["mixed_time_format"]:
            fields = [f for f, v in (("scheduled_time", scheduled), ("actual_time", actual)) if v]
            field = rng.choice(fields)
            old = scheduled if field == "scheduled_time" else actual
            new = reformat_time(rng, old)
            log.append((*key, "mixed_time_format", f"{field}: {old} -> {new}"))
            if field == "scheduled_time":
                scheduled = new
            else:
                actual = new

        raw.append({
            "train_number": c["train_number"],
            "run_date": c["run_date"].isoformat(),
            "station": c["station_code"],
            "scheduled_time": scheduled,
            "actual_time": actual,
            "delay": delay,
            "status": c["status"],
            "batch_id": c["batch_id"],
        })
    return raw, log

if __name__ == "__main__":
    import random
    from collections import Counter
    from datetime import date, timedelta

    from reference_data import get_connection
    from running_status import load_timetable, make_run

    with get_connection() as conn:
        timetable = load_timetable(conn)

    rng = random.Random(1)
    clean = []
    for days_ago in range(90, 0, -1):
        for train in sorted(timetable):
            run_date = date.today() - timedelta(days=days_ago)
            clean.extend(make_run(rng, train, run_date, timetable[train], "test"))

    raw, log = build_raw(clean, rng)
    print(f"{len(clean)} clean rows, {len(raw)} raw rows")
    print(f"Problems: {dict(Counter(entry[3] for entry in log))}")
    for entry in log:
        if entry[3] == "midnight_crossing":
            print(entry)
            break
    for row in raw[:3]:
        print(row)