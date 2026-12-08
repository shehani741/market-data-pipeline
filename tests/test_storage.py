import sqlite3
from datetime import date

import pytest

from market_data.models import FxRate
from market_data.storage import RateRepository


def rate(day, value, quote="USD"):
    return FxRate(date(2026, 11, day), "EUR", quote, value)


def test_saves_and_reads_series_in_date_order():
    repo = RateRepository()
    repo.save([rate(3, 1.11), rate(2, 1.10), rate(4, 1.12)])
    assert repo.get_series("EUR", "USD") == [
        (date(2026, 11, 2), 1.10),
        (date(2026, 11, 3), 1.11),
        (date(2026, 11, 4), 1.12),
    ]


def test_saving_same_day_twice_updates_instead_of_duplicating():
    repo = RateRepository()
    repo.save([rate(2, 1.10)])
    repo.save([rate(2, 1.15)])
    assert repo.count() == 1
    assert repo.get_series("EUR", "USD") == [(date(2026, 11, 2), 1.15)]


def test_series_only_contains_requested_pair():
    repo = RateRepository()
    repo.save([rate(2, 1.10, "USD"), rate(2, 11.5, "SEK")])
    assert repo.get_series("EUR", "SEK") == [(date(2026, 11, 2), 11.5)]


@pytest.mark.parametrize("bad_value", [0, -1.5])
def test_database_rejects_non_positive_rates(bad_value):
    repo = RateRepository()
    with pytest.raises(sqlite3.IntegrityError):
        repo.save([rate(2, bad_value)])


def test_data_persists_in_a_database_file(tmp_path):
    db_file = tmp_path / "rates.db"
    first = RateRepository(db_file)
    first.save([rate(2, 1.10)])
    first.close()
    second = RateRepository(db_file)
    assert second.count() == 1


def test_series_can_be_limited_to_a_date_range():
    repo = RateRepository()
    repo.save([rate(2, 1.10), rate(3, 1.11), rate(4, 1.12), rate(5, 1.13)])
    assert repo.get_series("EUR", "USD", start=date(2026, 11, 3), end=date(2026, 11, 4)) == [
        (date(2026, 11, 3), 1.11),
        (date(2026, 11, 4), 1.12),
    ]