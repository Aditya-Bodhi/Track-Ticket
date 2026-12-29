# Data Dictionary

Tables created so far. All of them live in the Postgres database `track_ticket`.

## Schema `reference`

Loaded from the CSV files in `data/reference/` by the scripts in `loader/`.

### `reference.trains`
| Column | Type | Meaning |
|---|---|---|
| `train_number` | text, primary key | Train number, for example `12123` |
| `train_name` | text | Train name |
| `direction` | text | `DOWN` (CSMT to Pune) or `UP` (Pune to CSMT) |
| `paired_train_number` | text, optional | The train running the opposite way |

### `reference.stations`
| Column | Type | Meaning |
|---|---|---|
| `station_code` | text, primary key | Station code, for example `KYN` |
| `station_name` | text | Canonical station name |

### `reference.station_aliases`
| Column | Type | Meaning |
|---|---|---|
| `alias` | text, primary key | Another way a station name can be written |
| `station_code` | text | The station it refers to (links to `stations`) |

### `reference.train_stops`
| Column | Type | Meaning |
|---|---|---|
| `train_number` | text | Train (links to `trains`) |
| `stop_sequence` | integer | Stop number along the route: 1, 2, 3... |
| `station_code` | text | Station (links to `stations`) |
| `arrival_time` | time, optional | Scheduled arrival (empty at the first stop) |
| `departure_time` | time, optional | Scheduled departure (empty at the last stop) |
| `day_offset` | integer | Days after the journey start (0 = same day) |
| `distance_km` | numeric(6,1) | Distance from the train's starting station |
| `avg_delay_min` | integer, optional | Average delay in minutes (empty if unknown) |

Primary key: `train_number` + `stop_sequence`. A train cannot stop at the same station twice.

### `reference.coach_types`
| Column | Type | Meaning |
|---|---|---|
| `coach_type` | text, primary key | Coach type, for example `Chair Car` |
| `description` | text, optional | Plain-words description |
| `seats_per_coach` | integer | Seats in one coach of this type |
| `bookable` | boolean | `true` if seats can be reserved in advance |

### `reference.coach_positions`
| Column | Type | Meaning |
|---|---|---|
| `train_number` | text | Train (links to `trains`) |
| `position` | integer | Slot in the rake: 1 is the coach nearest the engine |
| `coach_label` | text | Label painted on the coach, for example `D1` |
| `coach_type` | text | Type of coach (links to `coach_types`) |

Primary key: `train_number` + `position`. Labels such as `GS` can repeat within a train.

### `reference.seats`
| Column | Type | Meaning |
|---|---|---|
| `coach_type` | text | Coach type (links to `coach_types`) |
| `seat_number` | integer | Seat number within a coach of this type |
| `seat_position` | text | `WINDOW`, `MIDDLE` or `AISLE` |

## Schema `raw`

Data exactly as the generator writes it, with problems included. Every data column is text on purpose.

### `raw.bookings`
| Column | Type | Meaning |
|---|---|---|
| `raw_id` | bigint, primary key | Row identifier created by the database |
| `pnr` | text | Booking reference number |
| `train_number` | text | Train |
| `journey_date` | text | Date of the journey |
| `boarding_station` | text | Where the passenger gets on |
| `destination_station` | text | Where the passenger gets off |
| `coach` | text | Coach label |
| `seat` | text | Seat number |
| `fare` | text | Fare in rupees (invented, not real IRCTC fares) |
| `status` | text | `CONFIRMED`, `CANCELLED` or `TRAIN_CANCELLED` |
| `booked_at` | text | When the booking was made |
| `cancelled_at` | text | When it was cancelled (empty if not) |
| `ticket_class` | text | `RESERVED` or `UNRESERVED` (General, no coach or seat) |
| `batch_id` | text | Which generator run produced the row |
| `ingested_at` | timestamptz | When the row was loaded |

Schemas `staging`, `marts`, `quarantine` and `quality` exist but have no tables yet.

## Schema `quality`

### `quality.clean_bookings`
The correct version of every generated booking, with proper types. The pipeline's output is compared against this table.

| Column | Type | Meaning |
|---|---|---|
| `batch_id` | text | Generator run that produced the row |
| `pnr` | text | Booking reference (with `batch_id`, the primary key) |
| `train_number` | text | Train |
| `journey_date` | date | Date of the journey |
| `boarding_station` | text | Station code where the passenger gets on |
| `destination_station` | text | Station code where the passenger gets off |
| `coach` | text, optional | Coach label (empty for `UNRESERVED` tickets) |
| `seat` | integer, optional | Seat number (empty for `UNRESERVED` tickets) |
| `fare` | numeric(8,2) | Fare in rupees (invented) |
| `status` | text | `CONFIRMED`, `CANCELLED` or `TRAIN_CANCELLED` |
| `booked_at` | timestamp | When the booking was made |
| `cancelled_at` | timestamp, optional | When it was cancelled |
| `ticket_class` | text | `RESERVED` or `UNRESERVED` |

### `quality.injection_log`
One row for every problem the generator injected on purpose.

| Column | Type | Meaning |
|---|---|---|
| `log_id` | bigint, primary key | Row identifier |
| `batch_id` | text | Generator run |
| `pnr` | text | The booking that was damaged |
| `problem_type` | text | `station_name_variant`, `mixed_time_format`, `coach_label_variant`, `orphan_record`, `duplicate_row` or `out_of_order` |
| `detail` | text | What changed, for example `coach: D1 -> D-1` |
| `logged_at` | timestamptz | When the row was logged |

### `raw.running_status`
Running status as the feed delivers it. Times have no date, and the delay is text.

| Column | Type | Meaning |
|---|---|---|
| `raw_id` | bigint, primary key | Row identifier created by the database |
| `train_number` | text | Train |
| `run_date` | text | Date the train run started |
| `station` | text | Station code |
| `scheduled_time` | text | Scheduled time of day: arrival, or departure at the first stop. Formats vary |
| `actual_time` | text, optional | Actual time of day, no date. After a midnight crossing it looks earlier than the schedule. Empty for cancelled runs |
| `delay` | text, optional | Delay as text, such as `RT`, `15 min`, `15` or `+15` |
| `status` | text | `RAN` or `CANCELLED` |
| `batch_id` | text | Generator run |
| `ingested_at` | timestamptz | When the row was loaded |

### `quality.clean_running_status`
The correct running status, with full timestamps.

| Column | Type | Meaning |
|---|---|---|
| `batch_id` | text | Generator run |
| `train_number` | text | Train |
| `run_date` | date | Date the train run started |
| `stop_sequence` | integer | Stop number along the route |
| `station_code` | text | Station |
| `scheduled_at` | timestamp | Scheduled arrival (departure at the first stop) |
| `actual_at` | timestamp, optional | Actual time, on the next date after a midnight crossing |
| `delay_min` | integer, optional | Delay in minutes (negative means early) |
| `status` | text | `RAN` or `CANCELLED` |

### `quality.running_injection_log`
One row for every running status problem injected on purpose.

| Column | Type | Meaning |
|---|---|---|
| `log_id` | bigint, primary key | Row identifier |
| `batch_id` | text | Generator run |
| `train_number` | text | Train |
| `run_date` | text | Date of the run |
| `station` | text | Station |
| `problem_type` | text | `delay_text_format`, `mixed_time_format` or `midnight_crossing` |
| `detail` | text | What changed |
| `logged_at` | timestamptz | When the row was logged |