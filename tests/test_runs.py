from datetime import date, timedelta

from runs import TRAIN_CANCEL_RATE, train_run_cancelled


def test_same_train_and_date_always_give_same_answer():
    for day in range(30):
        run_date = date(2026, 12, 1) + timedelta(days=day)
        assert train_run_cancelled("12123", run_date) == train_run_cancelled("12123", run_date)


def test_cancellation_rate_is_close_to_target():
    trains = [f"{11000 + n}" for n in range(40)]
    dates = [date(2025, 1, 1) + timedelta(days=d) for d in range(500)]
    cancelled = sum(train_run_cancelled(t, d) for t in trains for d in dates)
    expected = len(trains) * len(dates) * TRAIN_CANCEL_RATE
    assert expected * 0.5 < cancelled < expected * 1.5