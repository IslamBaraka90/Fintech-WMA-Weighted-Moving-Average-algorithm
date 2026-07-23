"""Yahoo Finance use-cases — offline by default, live behind a marker.

    pytest              # offline
    pytest -m live      # also run the live Yahoo Finance download
"""

from pathlib import Path

import pytest

from fintech_wma import StreamingWMA, load_close_series, wma, wma_over_yahoo

FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_yahoo_ohlcv.csv"


def test_load_close_series_prefers_adjusted_close():
    closes = load_close_series(FIXTURE)
    assert len(closes) == 20
    assert closes[0] == pytest.approx(100.80)


def test_wma_over_yahoo_matches_manual_pipeline():
    closes = load_close_series(FIXTURE)
    assert wma_over_yahoo(FIXTURE, window=5) == wma(closes, window=5)


def test_streaming_and_batch_agree_on_market_data():
    closes = load_close_series(FIXTURE)
    streamed = StreamingWMA(window=10).update_many(closes)
    batch = wma(closes, window=10)
    for a, b in zip(streamed, batch):
        if a is None or b is None:
            assert a is b
        else:
            assert a == pytest.approx(b, abs=1e-12)


def test_warmup_length_equals_window_minus_one():
    window = 8
    out = wma_over_yahoo(FIXTURE, window=window)
    assert out[: window - 1] == [None] * (window - 1)
    assert out[window - 1] is not None


@pytest.mark.live
def test_live_yahoo_download_smoke():
    pytest.importorskip("yfinance")
    from fintech_wma import fetch_close_series

    closes = fetch_close_series("AAPL", period="1mo", interval="1d")
    assert len(closes) > 5
    assert wma(closes, window=5)[-1] is not None
