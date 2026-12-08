from datetime import date

import requests

from market_data.models import FxRate


class FxApiError(Exception):
    """Raised when the exchange-rate API returns an error or unexpected data."""


class FrankfurterClient:
    """Fetches daily exchange rates from the free Frankfurter API."""

    BASE_URL = "https://api.frankfurter.dev/v1"

    def __init__(self, session=None, timeout=10):
        self.session = session or requests.Session()
        self.timeout = timeout

    def get_rates(self, start: date, end: date, base: str, quotes: list[str]) -> list[FxRate]:
        if start > end:
            raise ValueError("start date must be on or before end date")
        url = f"{self.BASE_URL}/{start.isoformat()}..{end.isoformat()}"
        params = {"base": base, "symbols": ",".join(quotes)}
        response = self.session.get(url, params=params, timeout=self.timeout)
        if response.status_code != 200:
            raise FxApiError(f"API returned status {response.status_code}")
        return self.parse_timeseries(response.json())

    @staticmethod
    def parse_timeseries(payload: dict) -> list[FxRate]:
        try:
            base = payload["base"]
            rates_by_day = payload["rates"]
        except KeyError as missing:
            raise FxApiError(f"missing field in response: {missing}") from None

        rates = []
        for day_text, quotes in rates_by_day.items():
            day = date.fromisoformat(day_text)
            for quote, value in quotes.items():
                rates.append(FxRate(day, base, quote, float(value)))
        return sorted(rates, key=lambda r: (r.quote, r.day))