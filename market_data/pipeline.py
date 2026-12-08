import argparse
from datetime import date

from market_data.analytics import summarise
from market_data.client import FrankfurterClient
from market_data.storage import RateRepository


class MarketDataPipeline:
    """Fetch rates from the API, store them, and summarise each currency pair."""

    def __init__(self, client, repository):
        self.client = client
        self.repository = repository

    def run(self, start: date, end: date, base: str, quotes: list[str]) -> dict:
        rates = self.client.get_rates(start, end, base, quotes)
        self.repository.save(rates)
        return {quote: summarise(self.repository.get_series(base, quote, start, end)) for quote in quotes}


def format_report(base: str, report: dict) -> str:
    lines = [f"Exchange rates against {base}"]
    for quote, s in report.items():
        lines.append(
            f"{base}/{quote}: {s['first_rate']:.4f} -> {s['last_rate']:.4f} "
            f"({s['total_change_pct']:+.2f}%), "
            f"annualised volatility {s['annualised_volatility_pct']:.2f}% "
            f"[{s['first_day']} to {s['last_day']}]"
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fetch, store and analyse daily exchange rates.")
    parser.add_argument("--start", required=True, type=date.fromisoformat, help="YYYY-MM-DD")
    parser.add_argument("--end", required=True, type=date.fromisoformat, help="YYYY-MM-DD")
    parser.add_argument("--base", default="EUR")
    parser.add_argument("--quotes", default="USD,SEK", help="comma-separated, e.g. USD,SEK")
    parser.add_argument("--db", default="rates.db")
    args = parser.parse_args(argv)

    base = args.base.upper()
    quotes = [q.strip().upper() for q in args.quotes.split(",")]
    repository = RateRepository(args.db)
    try:
        pipeline = MarketDataPipeline(FrankfurterClient(), repository)
        report = pipeline.run(args.start, args.end, base, quotes)
        print(format_report(base, report))
        print(f"Stored {repository.count()} rates in {args.db}")
    finally:
        repository.close()


if __name__ == "__main__":
    main()