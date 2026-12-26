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