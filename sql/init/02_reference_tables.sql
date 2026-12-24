-- Reference tables loaded from the CSVs in data/reference/

CREATE TABLE IF NOT EXISTS reference.trains (
    train_number        TEXT PRIMARY KEY,
    train_name          TEXT NOT NULL,
    direction           TEXT NOT NULL CHECK (direction IN ('DOWN', 'UP')),
    paired_train_number TEXT
);

CREATE TABLE IF NOT EXISTS reference.stations (
    station_code TEXT PRIMARY KEY,
    station_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.train_stops (
    train_number   TEXT NOT NULL REFERENCES reference.trains (train_number),
    stop_sequence  INTEGER NOT NULL,
    station_code   TEXT NOT NULL REFERENCES reference.stations (station_code),
    arrival_time   TIME,
    departure_time TIME,
    day_offset     INTEGER NOT NULL DEFAULT 0,
    distance_km    NUMERIC(6,1) NOT NULL,
    avg_delay_min  INTEGER,
    PRIMARY KEY (train_number, stop_sequence),
    UNIQUE (train_number, station_code)
);

CREATE TABLE IF NOT EXISTS reference.coach_types (
    coach_type      TEXT PRIMARY KEY,
    description     TEXT,
    seats_per_coach INTEGER NOT NULL,
    bookable        BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.coach_positions (
    train_number TEXT    NOT NULL REFERENCES reference.trains (train_number),
    position     INTEGER NOT NULL,
    coach_label  TEXT    NOT NULL,
    coach_type   TEXT    NOT NULL REFERENCES reference.coach_types (coach_type),
    PRIMARY KEY (train_number, position)
);

CREATE TABLE IF NOT EXISTS reference.seats (
    coach_type    TEXT    NOT NULL REFERENCES reference.coach_types (coach_type),
    seat_number   INTEGER NOT NULL,
    seat_position TEXT    NOT NULL CHECK (seat_position IN ('WINDOW', 'MIDDLE', 'AISLE')),
    PRIMARY KEY (coach_type, seat_number)
);

CREATE TABLE IF NOT EXISTS reference.station_aliases (
    alias        TEXT PRIMARY KEY,
    station_code TEXT NOT NULL REFERENCES reference.stations (station_code)
);

