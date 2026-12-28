import re
from datetime import datetime

# Share of rows hit by each problem. Change a number here to change the mess level.
RATES = {
    "station_name_variant": 0.05,
    "mixed_time_format": 0.08,
    "coach_label_variant": 0.04,
    "duplicate_row": 0.03,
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


def inject_all(rows, rng, aliases):
    """rows: list of dicts with text values. Returns (messy_rows, log)."""
    log = []
    rows = [dict(r) for r in rows]
    inject_station_variants(rows, rng, aliases, RATES["station_name_variant"], log)
    inject_mixed_formats(rows, rng, RATES["mixed_time_format"], log)
    inject_coach_variants(rows, rng, RATES["coach_label_variant"], log)
    rows = inject_duplicates(rows, rng, RATES["duplicate_row"], log)  # last, so copies carry the damage
    return rows, log