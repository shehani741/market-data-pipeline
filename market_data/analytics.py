import math
from statistics import mean, stdev

TRADING_DAYS_PER_YEAR = 252


def daily_returns(rates: list[float]) -> list[float]:
    """Change from one day to the next, as decimals (0.01 means +1%)."""
    return [today / yesterday - 1 for yesterday, today in zip(rates, rates[1:])]


def annualised_volatility(returns: list[float]) -> float:
    """Standard deviation of daily returns, scaled to a year."""
    if len(returns) < 2:
        raise ValueError("need at least two returns to measure volatility")
    return stdev(returns) * math.sqrt(TRADING_DAYS_PER_YEAR)


def moving_average(values: list[float], window: int) -> list[float]:
    if window < 1:
        raise ValueError("window must be at least 1")
    return [mean(values[i - window + 1 : i + 1]) for i in range(window - 1, len(values))]


def summarise(series):
    """Summarise a list of (day, rate) pairs, oldest first."""
    if len(series) < 3:
        raise ValueError("need at least three days of data")
    rates = [rate for _, rate in series]
    returns = daily_returns(rates)
    return {
        "first_day": series[0][0],
        "last_day": series[-1][0],
        "first_rate": rates[0],
        "last_rate": rates[-1],
        "total_change_pct": (rates[-1] / rates[0] - 1) * 100,
        "annualised_volatility_pct": annualised_volatility(returns) * 100,
    }