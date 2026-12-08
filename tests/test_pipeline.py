from datetime import date

import pytest

import market_data.pipeline as pipeline_module
from market_data.client import FrankfurterClient
from market_data.models import FxRate
from market_data.pipeline import MarketDataPipeline, format_report
from market_data.storage import RateRepository


def test_pipeline_fetches_stores_and_summarises(make_session):
    repo = RateRepository()
    pipeline = MarketDataPipeline(FrankfurterClient(session=make_session()), repo)
    report = pipeline.run(date(2026, 11, 2), date(2026, 11, 5), "EUR", ["USD", "SEK"])
    assert repo.count() == 8
    assert set(report) == {"USD", "SEK"}
    assert report["USD"]["total_change_pct"] == pytest.approx((1.1220 / 1.1000 - 1) * 100)


def test_report_text_lists_each_pair(make_session):
    pipeline = MarketDataPipeline(FrankfurterClient(session=make_session()), RateRepository())
    report = pipeline.run(date(2026, 11, 2), date(2026, 11, 5), "EUR", ["USD", "SEK"])
    text = format_report("EUR", report)
    assert "EUR/USD: 1.1000 -> 1.1220 (+2.00%)" in text
    assert "EUR/SEK" in text


def test_command_line_run(monkeypatch, make_session, tmp_path, capsys):
    session = make_session()
    monkeypatch.setattr(pipeline_module, "FrankfurterClient", lambda: FrankfurterClient(session=session))
    db_file = tmp_path / "rates.db"
    pipeline_module.main(["--start", "2026-11-02", "--end", "2026-11-05", "--db", str(db_file)])
    output = capsys.readouterr().out
    assert "EUR/USD" in output
    assert "Stored 8 rates" in output
    assert db_file.exists()


def test_report_only_covers_requested_period_when_database_has_older_runs(make_session):
    repo = RateRepository()
    repo.save([FxRate(date(2026, 12, 1), "EUR", "USD", 1.50)])  # data left over from another run
    pipeline = MarketDataPipeline(FrankfurterClient(session=make_session()), repo)
    report = pipeline.run(date(2026, 11, 2), date(2026, 11, 5), "EUR", ["USD"])
    assert report["USD"]["last_day"] == date(2026, 11, 5)
    assert report["USD"]["last_rate"] == 1.1220