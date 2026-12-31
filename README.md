# Track Ticket

A data engineering project built around Indian Railways trains on the Mumbai CSMT to Pune route: 6 down trains (CSMT to Pune) and their 6 up trains (Pune to CSMT).

The project starts from real timetable and coach-position data. Because live running and booking data isn't available, a generator will create realistic but deliberately messy data (delays, bookings, duplicates, station name variants and more), and the pipeline will clean it and prove that it did.

> The generated data is fake. The point of the project is the pipeline, not the numbers.

**Status: in progress**

## What works so far

- PostgreSQL 16 running in Docker Compose
- Database schemas: `reference`, `raw`, `staging`, `marts`, `quarantine`, `quality`
- Seven reference tables, loaded from CSV files by Python scripts:
  `trains`, `stations`, `station_aliases`, `train_stops`, `coach_types`, `coach_positions`, `seats`
- Timetable cleaning in code (`Start`/`End` markers, `km` and `Min` units, two time formats, blank lines)

## Planned

- Data generator for running status and bookings, with documented problems injected at known rates
- Airflow DAG: generate, load raw, validate, transform
- dbt models (raw, staging, marts) with tests
- Quarantine table and a data quality report
- pytest tests and GitHub Actions
- Optional Streamlit dashboard

## Tech stack

Python (pandas, psycopg), PostgreSQL, Docker Compose. Airflow, dbt, pytest and GitHub Actions are planned.

## Project structure

```
data/reference/     timetables, trains, stations, coach and seat CSVs
loader/             scripts that load the CSVs into PostgreSQL
sql/init/           SQL that creates the schemas and reference tables
docs/               data notes (more documentation coming)
docker-compose.yml  PostgreSQL service
```

## Running it locally

1. Copy `.env.example` to `.env` and set your own password.
2. Start the database:
   ```powershell
   docker compose up -d
   ```
3. Create the schemas and tables (PowerShell):
   ```powershell
   Get-Content sql\init\01_create_schemas.sql | docker compose exec -T postgres psql -U track_ticket -d track_ticket
   Get-Content sql\init\02_reference_tables.sql | docker compose exec -T postgres psql -U track_ticket -d track_ticket
   ```
4. Set up Python and load the reference data. The order matters, because some tables point to others:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   python loader\load_stations.py
   python loader\load_trains.py
   python loader\load_coach_types.py
   python loader\load_coach_positions.py
   python loader\load_seats.py
   python loader\load_station_aliases.py
   python loader\load_train_stops.py
   ```

The database is exposed on port 5433, so it doesn't clash with a local PostgreSQL on 5432.

## Data notes

Sources, fixes and known issues in the reference data are in [docs/data_notes.md](docs/data_notes.md).

## Generating data

With the database running and the reference data loaded:

    python generator/write_raw_bookings.py
    python generator/write_raw_running_status.py

Empty the raw, clean and log tables before a new run (see docs/troubleshooting.md).