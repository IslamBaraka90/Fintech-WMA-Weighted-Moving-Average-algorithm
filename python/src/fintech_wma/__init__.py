"""Fintech WMA — Weighted Moving Average algorithm.

A small, well-specified, cross-language reference implementation of the linearly
weighted (newest-heavy) moving average as used in financial technical analysis,
plus a generalization to arbitrary custom weights.

Companion article (canonical): https://thefintechbuilder.com/technical-indicators/trend-smoothing/wma/
Catalog topic id: D07-F01-A03  (Domain D07 — Technical Indicators / Family D07-F01 — Trend Smoothing)
"""

from __future__ import annotations

from .core import (
    WMAValidationError,
    linear_weights,
    weighted_moving_average,
    wma,
)
from .streaming import StreamingWMA
from .yahoo import fetch_close_series, load_close_series, wma_over_yahoo

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "WMAValidationError",
    "wma",
    "weighted_moving_average",
    "linear_weights",
    "StreamingWMA",
    "load_close_series",
    "fetch_close_series",
    "wma_over_yahoo",
]
