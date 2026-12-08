from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class FxRate:
    """One exchange rate: 1 unit of `base` buys `rate` units of `quote` on `day`."""

    day: date
    base: str
    quote: str
    rate: float