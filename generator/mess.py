# Problem injectors. Each one damages some rows and writes what it did to a log.

# Share of rows hit by each problem. Change a number here to change the mess level.
RATES = {
    "station_name_variant": 0.05,
    "duplicate_row": 0.03,
}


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
    rows = inject_duplicates(rows, rng, RATES["duplicate_row"], log)
    return rows, log