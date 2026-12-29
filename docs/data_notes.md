# CSV Files 
## Track Ticker/data/reference/timetables
11007 Deccan Express.csv - Time table for Deccan Express (DOWN) from CSMT to PUNE.
11008 Deccan Express.csv - Time table for Deccan Express (UP) from PUNE to CSMT.
11009 Sinhagad Express.csv - Time table for Sinhagad Express (DOWN) from CSMT to PUNE.
11010 Sinhagad Express.csv - Time table for Sinhagad Express (UP) from PUNE to CSMT.
12123 Deccan Queen.csv - Time table for Deccan Queen (DOWN) from CSMT to PUNE.
12124 Deccan Queen.csv - Time table for Deccan Queen (UP) from PUNE to CSMT.
12125 Pragati Express.csv - Time table for Pragati Express (DOWN) from CSMT to PUNE.
12126 Pragati Express.csv - Time table for Pragati Express (UP) from PUNE to CSMT.
12127 Intercity Express.csv - Time table for Intercity Express (DOWN) from CSMT to PUNE.
12128 Intercity Express.csv - Time table for Intercity Express (UP) from PUNE to CSMT.
22105 Indrayani Express.csv - Time table for Indrayani Express (DOWN) from CSMT to PUNE.
22106 Indrayani Express.csv - Time table for Indrayani Express (UP) from PUNE to CSMT.

## Generated data
- Bookings are produced by a simplified simulation, not by IRCTC's real booking algorithm.
- One row is one seat (no multi-passenger PNRs). Seats are picked at random.
- No quotas (Tatkal, ladies, etc.), waitlist or RAC. Statuses are CONFIRMED, CANCELLED (by passenger, about 10%) and TRAIN_CANCELLED (very rare).
- A seat can be sold again for another part of the route, or after a cancellation, but never twice for the same leg at the same time.
- Booking times are simplified: bookings happen between 30 days before the journey and 2 hours before midnight of the journey day.
- Train and date choices are uniformly random, with no weekend or holiday peaks.
- General (unreserved) tickets have no coach and no seat, and any number of people can hold one for the same train, date and segment. They are only generated for journeys up to today, on trains that have a General coach, at about 15% of tickets on those trains. Their fares are invented (0.25 per km, minimum 5).
- Injected problems and their target rates: station name variants 5%, mixed date and time formats 8%, coach label variants 4%, orphan records 1%, duplicate rows 3%, out-of-order rows 5%.
- Orphan rows are extra rows that are not in `quality.clean_bookings`, so a correct pipeline must reject all of them.
- Raw rows are sorted by `booked_at` before the problems are injected, so any row out of order is an injected one.
- Running status covers the last 90 days up to yesterday, for every train every day. The delay at each stop is random around that stop's average from the timetable (the train's mean if the stop has none), and never more than 3 minutes early. About 5% of runs have a disruption that adds 30 to 300 minutes from a random stop onwards.
- The raw feed keeps only the time of day. After a midnight crossing, `actual_time` looks earlier than `scheduled_time`, and the pipeline has to restore the date using the stop order and the delay. Crossings are not random: they happen whenever a delay carries a late arrival past 00:00 (seen on 22106 and 12128).
- In 30% of rows the delay is written as text: `RT` (right time, 0), `N min`, `N mins` or `+N`.
- Cancelled train runs (0.5%) are decided by a fixed rule shared with bookings, so both feeds agree on which runs were cancelled. Cancelled runs have no actual times.
- Station name variants are not injected into running status. Stations are always codes.