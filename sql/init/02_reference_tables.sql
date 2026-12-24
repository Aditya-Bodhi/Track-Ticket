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