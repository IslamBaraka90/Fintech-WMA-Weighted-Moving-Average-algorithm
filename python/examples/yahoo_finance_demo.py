"""Yahoo Finance demo: compute a WMA over real market data.

    python examples/yahoo_finance_demo.py            # offline fixture
    python examples/yahoo_finance_demo.py AAPL       # live (needs: pip install "fintech-wma[yahoo]")
"""

import sys
from pathlib import Path

from fintech_wma import fetch_close_series, load_close_series, wma

WINDOW = 10
FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "synthetic_yahoo_ohlcv.csv"


def main() -> None:
    if len(sys.argv) > 1:
        symbol = sys.argv[1]
        print(f"Downloading {symbol} from Yahoo Finance...")
        closes = fetch_close_series(symbol, period="6mo", interval="1d")
        label = f"{symbol} (live)"
    else:
        closes = load_close_series(FIXTURE)
        label = "synthetic fixture (offline)"

    values = wma(closes, window=WINDOW)
    latest = next((v for v in reversed(values) if v is not None), None)
    print(f"{label}: {len(closes)} closes, WMA(window={WINDOW}) latest = {latest:.4f}")


if __name__ == "__main__":
    main()
