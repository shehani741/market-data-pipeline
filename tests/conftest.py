import copy

import pytest

SAMPLE_PAYLOAD = {
    "amount": 1.0,
    "base": "EUR",
    "start_date": "2026-11-02",
    "end_date": "2026-11-05",
    "rates": {
        "2026-11-02": {"USD": 1.1000, "SEK": 11.50},
        "2026-11-03": {"USD": 1.1110, "SEK": 11.45},
        "2026-11-04": {"USD": 1.0999, "SEK": 11.60},
        "2026-11-05": {"USD": 1.1220, "SEK": 11.55},
    },
}


class FakeResponse:
    """Pretends to be a requests.Response."""

    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class FakeSession:
    """Pretends to be a requests.Session and remembers every call."""

    def __init__(self, response):
        self.response = response
        self.calls = []

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params, "timeout": timeout})
        return self.response


@pytest.fixture
def sample_payload():
    return copy.deepcopy(SAMPLE_PAYLOAD)


@pytest.fixture
def make_session():
    def _make(status_code=200, payload=None):
        body = copy.deepcopy(SAMPLE_PAYLOAD) if payload is None else payload
        return FakeSession(FakeResponse(status_code, body))

    return _make