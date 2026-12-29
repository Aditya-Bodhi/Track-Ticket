-- running_status: raw feed, answer key, and injection log.

CREATE TABLE IF NOT EXISTS raw.running_status (
    raw_id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    train_number     TEXT,
    run_date         TEXT,
    station          TEXT,
    scheduled_time   TEXT,
    actual_time      TEXT,
    delay            TEXT,
    status           TEXT,
    batch_id         TEXT,
    ingested_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS quality.clean_running_status (
    batch_id      TEXT      NOT NULL,
    train_number  TEXT      NOT NULL,
    run_date      DATE      NOT NULL,
    stop_sequence INTEGER   NOT NULL,
    station_code  TEXT      NOT NULL,
    scheduled_at  TIMESTAMP NOT NULL,
    actual_at     TIMESTAMP,
    delay_min     INTEGER,
    status        TEXT      NOT NULL CHECK (status IN ('RAN', 'CANCELLED')),
    PRIMARY KEY (batch_id, train_number, run_date, stop_sequence)
);

CREATE TABLE IF NOT EXISTS quality.running_injection_log (
    log_id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    batch_id     TEXT NOT NULL,
    train_number TEXT NOT NULL,
    run_date     TEXT NOT NULL,
    station      TEXT NOT NULL,
    problem_type TEXT NOT NULL,
    detail       TEXT,
    logged_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);