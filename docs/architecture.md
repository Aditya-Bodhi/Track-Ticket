# Architecture

## Data flow
1. Reference CSVs in `data/reference/` are loaded into the `reference` schema by the scripts in `loader/`.
2. The generators in `generator/` read the reference tables and create bookings and running status.
3. Each generator writes three things: damaged data to `raw`, the correct data to `quality.clean_*` (the answer key), and a log of every injected problem.
4. Planned: dbt turns `raw` into `staging` and `marts`, rejected rows go to `quarantine`, and a report in `quality` compares the result with the answer key.
5. Planned: Airflow runs these steps on a schedule.

## Schemas
`reference`, `raw`, `staging`, `marts`, `quarantine`, `quality`