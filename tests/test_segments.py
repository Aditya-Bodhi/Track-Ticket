from datetime import datetime

from bookings import segments_overlap, times_overlap


def test_overlapping_segments_clash():
    assert segments_overlap(1, 4, 3, 6)


def test_touching_segments_do_not_clash():
    # getting off at stop 4 and boarding at stop 4 is not a clash
    assert not segments_overlap(1, 4, 4, 6)


def test_separate_segments_do_not_clash():
    assert not segments_overlap(1, 2, 5, 6)


def test_overlapping_periods_clash():
    assert times_overlap(
        datetime(2026, 12, 1, 10), datetime(2026, 12, 1, 12),
        datetime(2026, 12, 1, 11), datetime(2026, 12, 1, 13),
    )


def test_cancelled_seat_is_free_again():
    # a booking cancelled at 12:00 does not block a new booking from 12:00
    assert not times_overlap(
        datetime(2026, 12, 1, 10), datetime(2026, 12, 1, 12),
        datetime(2026, 12, 1, 12), datetime.max,
    )