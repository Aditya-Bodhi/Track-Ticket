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

### Fixed
- Spelling of Kalyan Junction in two timetable CSVs

### Known issues
- The `sql/init` mount in `docker-compose.yml` is disabled, because it made container creation hang on a Windows folder. SQL files are loaded by hand for now.