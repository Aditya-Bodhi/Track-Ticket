# Changelog

## [Unreleased]

### Added
- Project folder skeleton (airflow, dbt, generator, data, sql, tests, docs, docker, loader)
- 12 timetable CSVs for CSMT to Pune trains (6 down, 6 up) in `data/reference/timetables`
- Reference CSVs: trains, stations, station aliases, coach types, coach positions, seats
- `docs/data_notes.md` describing the source data, fixes and known issues
- `.env.example` with Postgres variables
- `docker-compose.yml` with a PostgreSQL 16 service on port 5433
- `sql/init/01_create_schemas.sql`: schemas reference, raw, staging, marts, quarantine, quality
- `sql/init/02_reference_tables.sql`: seven reference tables with keys and constraints
- Python loader scripts in `loader/` that fill the reference tables from the CSVs, including cleaning of the timetables (Start/End, units, two time formats)
- `requirements.txt` for the loader
- README with project description, current status and local run instructions
- `sql/init/03_raw_tables.sql`: `raw.bookings` table (all text columns, with batch id and ingestion time)
- `generator/reference_data.py`: reads stops, bookable coaches and seats from the reference tables
- `generator/bookings.py`: booking generator with a seat-overlap rule, passenger cancellations (about 10%) and very rare train cancellations, checked by an independent overlap test
- Notes on the booking simulation and its simplifications in `docs/data_notes.md`
- `generator/write_raw_bookings.py`: generates bookings and writes them to `raw.bookings`, with a batch id for each run
- `sql/init/04_quality_tables.sql`: `quality.clean_bookings` (the answer key) and `quality.injection_log` (every injected problem)
- `generator/mess.py`: injectors for station name variants (5%), mixed date and time formats (8%), coach label variants (4%) and duplicate rows (3%)
- Unreserved General tickets (`ticket_class` column): no coach, no seat, no capacity limit, bought on the day of travel
- `sql/init/05_add_ticket_class.sql`: adds `ticket_class` to `raw.bookings` and `quality.clean_bookings`, and allows empty coach and seat in the answer key
- Orphan record injector (1%: rows pointing at an unknown train or station) and out-of-order injector (5%) in `generator/mess.py`
- `docs/troubleshooting.md` with problems met so far
- `sql/init/06_running_status_tables.sql`: `raw.running_status`, `quality.clean_running_status` and `quality.running_injection_log`
- `generator/runs.py`: one shared rule for which train runs are cancelled (0.5%), used by bookings and running status
- `generator/running_status.py`: delays around each stop's average, with occasional disruptions carried on to later stops
- `generator/mess_running.py`: delay as text, mixed time formats, and logging of midnight crossings
- `generator/write_raw_running_status.py`: writes 90 days of running status to the raw table, the answer key and the log
- MIT `LICENSE`
- `docs/architecture.md` with the data flow and the schemas
- `docs/data_problems.md`: table of the injected data problems, their rates and what the pipeline must do
- README sections on the data flow and on generating data
- `pytest.ini` and the first tests in `tests/test_segments.py` for the seat overlap rules
- dbt project in `dbt/` (dbt-core 1.12, Postgres adapter): `dbt_project.yml` and `profiles.yml` reading the database settings from environment variables
- dbt sources for the raw and reference tables (`dbt/models/staging/sources.yml`)
- dbt macros `parse_date` and `parse_timestamp` that turn the mixed date formats into real dates (unparseable values become NULL)
- `stg_bookings` staging model: typed columns for `raw.bookings`, with station and coach still uncleaned
- dbt and its dependencies in `requirements.txt`

### Fixed
- Spelling of Kalyan Junction in two timetable CSVs

### Known issues
- The `sql/init` mount in `docker-compose.yml` is disabled, because it made container creation hang on a Windows folder. SQL files are loaded by hand for now.

### Chnaged 
- Booking generator now uses the shared train run cancellation rule