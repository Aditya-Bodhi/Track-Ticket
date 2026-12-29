import hashlib

TRAIN_CANCEL_RATE = 0.005  # share of train runs (one train on one date) that are cancelled


def train_run_cancelled(train_number, run_date):
    """Same answer every time for the same train and date, so bookings and
    running_status always agree on which runs were cancelled."""
    digest = hashlib.sha256(f"{train_number}|{run_date.isoformat()}".encode()).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF < TRAIN_CANCEL_RATE