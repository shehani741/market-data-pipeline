from datetime import date

import pytest

from market_data.client import FrankfurterClient, FxApiError
from market_data.models import FxRate

START, END = date(2026, 11, 2), date(2026, 11, 5)


def test_builds_correct_request(make_session):
    session = make_session()
    FrankfurterClient(session=session).get_rates(START, END, "EUR", ["USD", "SEK"])
    call = session.calls[0]
    assert call["url"] == "https://api.frankfurter.dev/v1/2026-11-02..2026-11-05"
    assert call["params"] == {"base": "EUR", "symbols": "USD,SEK"}
    assert call["timeout"] == 10


def test_parses_response_into_fx_rates(make_session):
    rates = FrankfurterClient(session=make_session()).get_rates(START, END, "EUR", ["USD", "SEK"])
    assert len(rates) == 8
    assert rates[0] == FxRate(date(2026, 11, 2), "EUR", "SEK", 11.50)
    assert all(isinstance(r.rate, float) for r in rates)


def test_error_status_raises_fx_api_error(make_session):
    client = FrankfurterClient(session=make_session(status_code=404, payload={}))
    with pytest.raises(FxApiError, match="404"):
        client.get_rates(START, END, "EUR", ["USD"])


def test_missing_rates_field_raises_fx_api_error(make_session, sample_payload):
    del sample_payload["rates"]
    client = FrankfurterClient(session=make_session(payload=sample_payload))
    with pytest.raises(FxApiError, match="rates"):
        client.get_rates(START, END, "EUR", ["USD"])


def test_start_after_end_is_rejected_without_calling_api(make_session):
    session = make_session()
    with pytest.raises(ValueError):
        FrankfurterClient(session=session).get_rates(END, START, "EUR", ["USD"])
    assert session.calls == []