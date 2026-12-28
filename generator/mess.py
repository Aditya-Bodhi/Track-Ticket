import re
from datetime import datetime

# Share of rows hit by each problem. Change a number here to change the mess level.
RATES = {
    "station_name_variant": 0.05,
    "mixed_time_format": 0.08,
    "coach_label_variant": 0.04,
    "duplicate_row": 0.03,
    "orphan_record": 0.01,
    "out_of_order": 0.05,
}

TIMESTAMP_FORMATS = ["%Y-%m-%dT%H:%M", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M", "%d %b %Y %I:%M %p"]
DATE_FORMATS = ["%d-%m-%Y", "%d/%m/%Y", "%d %b %Y"]


def load_aliases(conn):
    """aliases[station_code] = [alias, ...] from reference.station_aliases."""
    aliases = {}
    for alias, code in conn.execute(
        "SELECT alias, station_code FROM reference.station_aliases ORDER BY alias"
    ):
        aliases.setdefault(code, []).append(alias)
    return aliases


def inject_station_variants(rows, rng, aliases, rate, log):
    """Replace a station code with another way of writing that station."""
    for row in rows:
        if rng.random() >= rate:
            continue
        field = rng.choice(["boarding_station", "destination_station"])
        code = row[field]
        options = [a for a in aliases.get(code, []) if a != code]
        if not options:
            continue
        new_name = rng.choice(options)
        log.append((row["pnr"], "station_name_variant", f"{field}: {code} -> {new_name}"))
        row[field] = new_name


def inject_mixed_formats(rows, rng, rate, log):
    """Rewrite a date or timestamp in a different format."""
    for row in rows:
        if rng.random() >= rate:
            continue
        fields = [f for f in ("booked_at", "cancelled_at", "journey_date") if row[f]]
        field = rng.choice(fields)
        value = row[field]
        if field == "journey_date":
            parsed = datetime.strptime(value, "%Y-%m-%d")
            new_value = parsed.strftime(rng.choice(DATE_FORMATS))
        else:
            parsed = datetime.strptime(value, "%Y-%m-%d %H:%M")
            new_value = parsed.strftime(rng.choice(TIMESTAMP_FORMATS))
        log.append((row["pnr"], "mixed_time_format", f"{field}: {value} -> {new_value}"))
        row[field] = new_value


def inject_coach_variants(rows, rng, rate, log):
    """Write a coach label such as D1 as D-1, D 1, d1 or D01."""
    for row in rows:
        if not row["coach"]:
            continue  # unreserved tickets have no coach
        if rng.random() >= rate:
            continue
        match = re.fullmatch(r"([A-Z]+)(\d+)", row["coach"])
        if not match:
            continue
        letters, number = match.groups()
        new_label = rng.choice([
            f"{letters}-{number}",
            f"{letters} {number}",
            f"{letters.lower()}{number}",
            f"{letters}{int(number):02d}",
        ])
        if new_label == row["coach"]:
            continue
        log.append((row["pnr"], "coach_label_variant", f"coach: {row['coach']} -> {new_label}"))
        row["coach"] = new_label


def inject_duplicates(rows, rng, rate, log):
    """Insert an exact copy of some rows at a random position."""
    result = list(rows)
    for row in rows:
        if rng.random() < rate:
            result.insert(rng.randrange(len(result) + 1), dict(row))
            log.append((row["pnr"], "duplicate_row", "exact copy of another row"))
    return result

def inject_orphans(rows, rng, rate, log):
    """Add extra rows that point at a train or station that does not exist.
    They get new PNRs and are not in the answer key, so the pipeline must reject them."""
    existing = {r["pnr"] for r in rows}
    result = list(rows)
    for _ in range(int(len(rows) * rate)):
        row = dict(rng.choice(rows))
        while True:
            pnr = "".join(rng.choices("0123456789", k=10))
            if pnr not in existing:
                break
        existing.add(pnr)
        row["pnr"] = pnr
        if rng.random() < 0.5:
            new_train = rng.choice(["11099", "12999", "22999", "99999"])
            detail = f"train_number: {row['train_number']} -> {new_train} (unknown train)"
            row["train_number"] = new_train
        else:
            new_station = rng.choice(["XYZ", "QQQ", "Nowhere Junction"])
            detail = f"boarding_station: {row['boarding_station']} -> {new_station} (unknown station)"
            row["boarding_station"] = new_station
        result.insert(rng.randrange(len(result) + 1), row)
        log.append((pnr, "orphan_record", detail))
    return result


def inject_out_of_order(rows, rng, rate, log):
    """Move some rows to a random place, so arrival order no longer follows booked_at."""
    result = list(rows)
    for _ in range(int(len(result) * rate)):
        old_position = rng.randrange(len(result))
        row = result.pop(old_position)
        new_position = rng.randrange(len(result) + 1)
        result.insert(new_position, row)
        log.append((row["pnr"], "out_of_order", f"moved from position {old_position} to {new_position}"))
    return result


def inject_all(rows, rng, aliases):
    """rows: list of dicts with text values. Returns (messy_rows, log)."""
    log = []
    rows = [dict(r) for r in rows]
    inject_station_variants(rows, rng, aliases, RATES["station_name_variant"], log)
    inject_mixed_formats(rows, rng, RATES["mixed_time_format"], log)
    inject_coach_variants(rows, rng, RATES["coach_label_variant"], log)
    rows = inject_orphans(rows, rng, RATES["orphan_record"], log)
    rows = inject_duplicates(rows, rng, RATES["duplicate_row"], log)  # copies carry earlier damage
    rows = inject_out_of_order(rows, rng, RATES["out_of_order"], log)  # last, so nothing re-sorts them
    return rows, log