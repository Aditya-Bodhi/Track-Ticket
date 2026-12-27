-- Answer key and injection log, used to prove the pipeline repairs the injected problems.

CREATE TABLE IF NOT EXISTS quality.clean_bookings (
    batch_id            TEXT        NOT NULL,
    pnr                 TEXT        NOT NULL,
    train_number        TEXT        NOT NULL,
    journey_date        DATE        NOT NULL,
    boarding_station    TEXT        NOT NULL,
    destination_station TEXT        NOT NULL,
    coach               TEXT        NOT NULL,
    seat                INTEGER     NOT NULL,
    fare                NUMERIC(8,2) NOT NULL,
    status              TEXT        NOT NULL,
    booked_at           TIMESTAMP   NOT NULL,
    cancelled_at        TIMESTAMP,
    PRIMARY KEY (batch_id, pnr)
);

CREATE TABLE IF NOT EXISTS quality.injection_log (
    log_id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    batch_id     TEXT NOT NULL,
    pnr          TEXT NOT NULL,
    problem_type TEXT NOT NULL,
    detail       TEXT,
    logged_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);