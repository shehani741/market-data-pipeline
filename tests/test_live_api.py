import os
from datetime import date

import pytest

from market_data.client import FrankfurterClient

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_LIVE_TESTS") != "1",
    reason="calls the real API; run with RUN_LIVE_TESTS=1",
)


def test_real_api_returns_rates():
    rates = FrankfurterClient().get_rates(date(2026, 11, 2), date(2026, 11, 6), "EUR", ["USD"])
    assert len(rates) > 0
    assert all(r.base == "EUR" and r.quote == "USD" and r.rate > 0 for r in rates)