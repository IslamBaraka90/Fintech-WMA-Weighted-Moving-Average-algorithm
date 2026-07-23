"""Yahoo Finance use-cases for the WMA package (network-optional).

* :func:`load_close_series` reads a Yahoo-schema OHLCV table (CSV path or a
  pandas DataFrame) and returns adjusted-close floats — no network required.
* :func:`fetch_close_series` performs the live download, importing ``yfinance``
  lazily so the package installs and its unit tests pass without it.

Consistent with The Fintech Builder content policy, the committed fixtures are
synthetic and merely mimic the Yahoo column schema.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from .core import wma
from .streaming import StreamingWMA

__all__ = ["load_close_series", "fetch_close_series", "wma_over_yahoo"]

_ADJ_CLOSE = "Adj Close"
_CLOSE = "Close"


def _rows_from_csv(path: str | Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_close_series(source: Any, *, column: str | None = None) -> list[float]:
    """Return a list of closing prices from an OHLCV source (offline).

    ``source`` may be a Yahoo-schema CSV path or a pandas ``DataFrame``.
    ``column`` defaults to ``"Adj Close"`` when present, else ``"Close"``.
    """
    if hasattr(source, "columns") and hasattr(source, "__getitem__"):
        columns = list(source.columns)
        chosen = column or (_ADJ_CLOSE if _ADJ_CLOSE in columns else _CLOSE)
        if chosen not in columns:
            raise KeyError(f"close column {chosen!r} not found in {columns!r}")
        return [float(value) for value in source[chosen].tolist()]

    rows = _rows_from_csv(source)
    if not rows:
        return []
    chosen = column or (_ADJ_CLOSE if _ADJ_CLOSE in rows[0] else _CLOSE)
    return [float(row[chosen]) for row in rows]


def fetch_close_series(
    symbol: str,
    *,
    period: str = "6mo",
    interval: str = "1d",
    auto_adjust: bool = True,
) -> list[float]:
    """Download a live close series from Yahoo Finance via ``yfinance``.

    Imported lazily; install with ``pip install "fintech-wma[yahoo]"``. Prefer
    :func:`load_close_series` in tests; reserve this for live demos.
    """
    try:
        import yfinance  # type: ignore
    except ModuleNotFoundError as error:  # pragma: no cover - env dependent
        raise ModuleNotFoundError(
            "fetch_close_series requires the optional 'yfinance' dependency. "
            'Install it with: pip install "fintech-wma[yahoo]"'
        ) from error

    frame = yfinance.download(symbol, period=period, interval=interval, auto_adjust=auto_adjust, progress=False)
    column = _CLOSE if auto_adjust else _ADJ_CLOSE
    if column not in frame.columns:
        column = _CLOSE
    return [float(value) for value in frame[column].dropna().tolist()]


def wma_over_yahoo(
    source: Any,
    window: int,
    *,
    column: str | None = None,
    streaming: bool = False,
) -> list[float | None]:
    """Load a close series and return its window-``window`` linear WMA.

    Set ``streaming=True`` to route the same data through
    :class:`~fintech_wma.streaming.StreamingWMA` (identical numbers).
    """
    closes = load_close_series(source, column=column)
    if streaming:
        return StreamingWMA(window=window).update_many(closes)
    return wma(closes, window)
