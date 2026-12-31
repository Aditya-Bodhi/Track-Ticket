# Injected data problems

| Problem | Feed | Rate | What the pipeline must do |
|---|---|---|---|
| `station_name_variant` | bookings | 5% | Map the name back to a station code using `reference.station_aliases` |
| `mixed_time_format` | both | 8% | Parse every format into one timestamp |
| `coach_label_variant` | bookings | 4% | Restore the real label, such as `D1` |
| `orphan_record` | bookings | 1% | Send to quarantine (unknown train or station) |
| `duplicate_row` | bookings | 3% | Keep one copy |
| `out_of_order` | bookings | 5% | Sort by `booked_at` |
| `delay_text_format` | running status | 30% | Turn `RT`, `15 min` and `+15` into minutes |
| `midnight_crossing` | running status | not random | Restore the next-day date from the stop order |