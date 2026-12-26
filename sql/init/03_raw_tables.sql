-- Raw tables: data exactly as generated, mess included. Everything is TEXT on purpose.

CREATE TABLE IF NOT EXISTS raw.bookings (
    raw_id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    pnr                 TEXT,
    train_number        TEXT,
    journey_date        TEXT,
    boarding_station    TEXT,
    destination_station TEXT,
    coach               TEXT,
    seat                TEXT,
    fare                TEXT,
    status              TEXT,
    booked_at           TEXT,
    cancelled_at        TEXT,
    batch_id            TEXT,
    ingested_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);