-- Adds unreserved (General) tickets: a ticket_class column, and coach/seat may now be empty.

ALTER TABLE raw.bookings
    ADD COLUMN IF NOT EXISTS ticket_class TEXT;

ALTER TABLE quality.clean_bookings
    ADD COLUMN IF NOT EXISTS ticket_class TEXT NOT NULL DEFAULT 'RESERVED'
    CHECK (ticket_class IN ('RESERVED', 'UNRESERVED'));

ALTER TABLE quality.clean_bookings ALTER COLUMN coach DROP NOT NULL;
ALTER TABLE quality.clean_bookings ALTER COLUMN seat DROP NOT NULL;