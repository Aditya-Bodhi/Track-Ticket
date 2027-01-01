select
    raw_id,
    trim(pnr)                                   as pnr,
    trim(train_number)                          as train_number,
    {{ parse_date('journey_date') }}            as journey_date,
    trim(boarding_station)                      as boarding_station_raw,
    trim(destination_station)                   as destination_station_raw,
    nullif(trim(coach), '')                     as coach_raw,
    nullif(trim(seat), '')::integer             as seat,
    fare::numeric(8, 2)                         as fare,
    trim(status)                                as status,
    {{ parse_timestamp('booked_at') }}          as booked_at,
    {{ parse_timestamp('cancelled_at') }}       as cancelled_at,
    trim(ticket_class)                          as ticket_class,
    batch_id,
    ingested_at
from {{ source('raw', 'bookings') }}