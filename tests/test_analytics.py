from datetime import date

import pytest

from market_data.analytics import annualised_volatility, daily_returns, moving_average, summarise


def test_daily_returns():
    assert daily_returns([100, 110, 99]) == pytest.approx([0.10, -0.10])


def test_volatility_is_zero_when_returns_never_change():
    assert annualised_volatility([0.01, 0.01, 0.01]) == pytest.approx(0.0)


def test_volatility_is_annualised():
    returns = [0.01, -0.01, 0.01, -0.01]
    daily_std = 0.011547005383792516
    assert annualised_volatility(returns) == pytest.approx(daily_std * 252 ** 0.5)


def test_volatility_needs_at_least_two_returns():
    with pytest.raises(ValueError):
        annualised_volatility([0.01])


def test_moving_average():
    assert moving_average([1, 2, 3, 4, 5], window=3) == pytest.approx([2, 3, 4])


@pytest.mark.parametrize("window", [0, -2])
def test_moving_average_rejects_invalid_window(window):
    with pytest.raises(ValueError):
        moving_average([1, 2, 3], window)


def test_summarise_total_change():
    series = [(date(2026, 11, 2), 1.00), (date(2026, 11, 3), 1.02), (date(2026, 11, 4), 1.05)]
    summary = summarise(series)
    assert summary["total_change_pct"] == pytest.approx(5.0)
    assert summary["first_day"] == date(2026, 11, 2)
    assert summary["last_day"] == date(2026, 11, 4)


def test_summarise_needs_three_days():
    with pytest.raises(ValueError):
        summarise([(date(2026, 11, 2), 1.0), (date(2026, 11, 3), 1.1)])