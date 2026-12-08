import sqlite3
from datetime import date

from market_data.models import FxRate


class RateRepository:
    """Stores exchange rates in a SQLite database."""

    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fx_rates (
                day   TEXT NOT NULL,
                base  TEXT NOT NULL,
                quote TEXT NOT NULL,
                rate  REAL NOT NULL CHECK (rate > 0),
                PRIMARY KEY (day, base, quote)
            )
            """
        )

    def save(self, rates: list[FxRate]) -> int:
        """Insert rates; if a day is already stored, update it instead of duplicating."""
        with self.conn:
            self.conn.executemany(
                """
                INSERT INTO fx_rates (day, base, quote, rate) VALUES (?, ?, ?, ?)
                ON CONFLICT (day, base, quote) DO UPDATE SET rate = excluded.rate
                """,
                [(r.day.isoformat(), r.base, r.quote, r.rate) for r in rates],
            )
        return len(rates)

    def get_series(self, base: str, quote: str, start: date | None = None, end: date | None = None) -> list[tuple[date, float]]:
        """Rates for one currency pair, oldest first, optionally limited to a date range."""
        query = "SELECT day, rate FROM fx_rates WHERE base = ? AND quote = ?"
        params = [base, quote]
        if start is not None:
            query += " AND day >= ?"
            params.append(start.isoformat())
        if end is not None:
            query += " AND day <= ?"
            params.append(end.isoformat())
        rows = self.conn.execute(query + " ORDER BY day", params).fetchall()
        return [(date.fromisoformat(day), rate) for day, rate in rows]

    def count(self) -> int:
        return self.conn.execute("SELECT COUNT(*) FROM fx_rates").fetchone()[0]

    def close(self):
        self.conn.close()