# Market Data Pipeline

![Tests](https://github.com/shehani741/market-data-pipeline/actions/workflows/tests.yml/badge.svg)

A Python data pipeline that fetches daily exchange rates from the Frankfurter API, stores them in SQLite, and calculates returns and annualised volatility.

## Features
- Object-oriented design: API client, database repository and pipeline classes
- SQLite storage with SQL constraints and upserts, so re-runs never create duplicates
- Analytics: daily returns, annualised volatility, moving averages
- Command-line interface with date-range filtering
- 25 automated pytest tests with a fake API (mocking), running in GitHub Actions on every push

## Example
```bash
python -m market_data.pipeline --start 2025-01-01 --end 2025-12-31 --quotes USD,GBP,JPY
```
```
EUR/USD: 1.0321 -> 1.1750 (+13.85%), annualised volatility 7.86% [2025-01-02 to 2025-12-31]
EUR/GBP: 0.8312 -> 0.8726 (+4.98%), annualised volatility 4.73% [2025-01-02 to 2025-12-31]
EUR/JPY: 162.0400 -> 184.0900 (+13.61%), annualised volatility 8.04% [2025-01-02 to 2025-12-31]
```

## Run it
```bash
pip install -r requirements.txt
python -m market_data.pipeline --start 2026-11-02 --end 2026-11-30 --quotes USD,SEK
pytest -v
```

## What I learned
- Designing testable code by injecting dependencies, so the API can be replaced with a fake in tests
- Making database loads idempotent with SQL upserts
- **Finding and fixing a real data bug:** when I ran the pipeline for different periods into the same database, one report mixed 2025 and 2026 data. I traced it to the query reading every stored row, added date-range filtering, and wrote regression tests that fail on the old code and pass on the fix.

## Tech stack
Python · requests · SQLite/SQL · pytest · GitHub Actions