# Fintech WMA — Weighted Moving Average Algorithm

> A canonical, well-specified, **cross-language (Python + TypeScript)** reference
> implementation of the **linearly Weighted Moving Average (WMA)** — newest-heavy
> smoothing — plus a generalization to arbitrary custom weights, a streaming
> online engine, and Yahoo Finance test cases.

<p>
  <img alt="Python" src="https://img.shields.io/badge/python-3.10%2B-blue">
  <img alt="TypeScript" src="https://img.shields.io/badge/typescript-5.7%2B-3178c6">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
  <img alt="Tests" src="https://img.shields.io/badge/tests-34%20py%20%2F%2024%20ts-brightgreen">
</p>

**📖 Full article (canonical):** **[Weighted Moving Average — The Fintech Builder](https://thefintechbuilder.com/technical-indicators/trend-smoothing/wma/)**

This repository is the runnable, production-oriented companion to that article.
The article teaches the concept; this repo is the code you install and build on.

🧭 **Browse all algorithms:** [Awesome FinTech Algorithms](https://github.com/IslamBaraka90/Fintech-Algorithms-Awesome) — the full index of the library.
🗂️ **This algorithm's domain:** [Technical Indicators](https://thefintechbuilder.com/domains/technical-indicators/) › **Trend Smoothing**
↔️ **Family siblings:** [SMA](https://github.com/IslamBaraka90/Fintech-SMA-Simple-Moving-Average-algorithm) (equal weights) · [EMA](https://github.com/IslamBaraka90/Fintech-EMA-Exponential-Moving-Average-algorithm) (exponential weights).

| | |
|---|---|
| **Catalog topic** | `D07-F01-A03` |
| **Domain** | D07 — Technical Indicators |
| **Family** | D07-F01 — Trend Smoothing |
| **Difficulty** | 1 / 5 |
| **Languages** | Python, TypeScript |

---

## Table of contents

- [What is a WMA?](#what-is-a-wma)
- [SMA vs EMA vs WMA](#sma-vs-ema-vs-wma)
- [Why this implementation](#why-this-implementation)
- [Install](#install)
- [Quickstart](#quickstart)
- [Custom weights](#custom-weights)
- [Streaming (live feeds)](#streaming-live-feeds)
- [Yahoo Finance use cases](#yahoo-finance-use-cases)
- [The mathematics](#the-mathematics)
- [Worked example (exact)](#worked-example-exact)
- [API reference](#api-reference)
- [Edge cases & limitations](#edge-cases--limitations)
- [Testing](#testing)
- [Related algorithms](#related-algorithms)
- [License](#license)

---

## What is a WMA?

A **linearly Weighted Moving Average** is a trailing average whose weights rise
linearly from `1` on the *oldest* observation in the window to `window` on the
*newest*, normalized by the triangular number `window(window+1)/2`:

```
WMA_t = (1·x_{t-window+1} + 2·x_{t-window+2} + … + window·x_t) / (1 + 2 + … + window)
```

It reacts faster than an equal-weight SMA (recent data counts more) while,
unlike the EMA, keeping a **true finite lookback** — anything older than
`window` steps has exactly zero weight. The first `window − 1` outputs are `null`.

## SMA vs EMA vs WMA

On the same input `10, 13, 12, 15, 14, 18` with window/span 3, the last value is:

| Method | Weights | Last value |
|---|---|--:|
| [SMA](https://github.com/IslamBaraka90/Fintech-SMA-Simple-Moving-Average-algorithm) | equal `1,1,1` | `47/3 ≈ 15.67` |
| [EMA](https://github.com/IslamBaraka90/Fintech-EMA-Exponential-Moving-Average-algorithm) | exponential, infinite tail | `95/6 ≈ 15.83` |
| **WMA** (this repo) | linear `1,2,3` | `97/6 ≈ 16.17` |

The WMA leans hardest on the newest value, so on a rising series it sits highest.

## Why this implementation

- **Canonical linear WMA** with an explicit `null` warm-up and the standard
  triangular-number normalization.
- **O(1) rolling update** via the identity
  `weighted_sum -= window_sum; weighted_sum += window · incoming`, with an
  overflow guard — no re-summing the window each step.
- **Custom-weight generalization** (`weighted_moving_average`) that recovers the
  SMA (equal weights) and the linear WMA (`1..window`) as special cases.
- **Strict validation** — missing / non-finite values rejected; inputs never
  mutated.
- **A streaming engine** (`StreamingWMA`) producing the *identical* numbers as
  the batch kernel, one observation at a time, with checkpoint/restore.
- **Cross-language parity** — Python and TypeScript assert the same acceptance
  values (`12, 41/3, 14, 97/6`).

## Install

**Python**

```bash
pip install fintech-wma                # core, zero dependencies
pip install "fintech-wma[yahoo]"       # + live Yahoo Finance (yfinance)
```

**TypeScript / JavaScript (Node ≥ 20)**

```bash
npm install fintech-wma
npm install yahoo-finance2             # optional, for live Yahoo Finance
```

## Quickstart

**Python**

```python
from fintech_wma import wma, StreamingWMA

wma([10, 13, 12, 15, 14, 18], window=3)
# [None, None, 12.0, 13.666…, 14.0, 16.166…]
```

**TypeScript**

```ts
import { wma, StreamingWMA } from "fintech-wma";

wma([10, 13, 12, 15, 14, 18], 3);
// [null, null, 12, 13.666…, 14, 16.166…]
```

## Custom weights

Beyond the linear `1..window` ladder, apply any weight vector (oldest → newest,
auto-normalized). This recovers the SMA and the linear WMA, and lets you build
arbitrary FIR-style smoothers:

```python
from fintech_wma import weighted_moving_average, linear_weights

weighted_moving_average(prices, [1, 1, 1])          # == SMA(window=3)
weighted_moving_average(prices, linear_weights(3))  # == wma(prices, 3)
weighted_moving_average(prices, [1, 1, 5])          # your own newest-heavy shape
```

```ts
import { weightedMovingAverage, linearWeights } from "fintech-wma";

weightedMovingAverage(prices, linearWeights(3)); // == wma(prices, 3)
```

## Streaming (live feeds)

`StreamingWMA` keeps an O(window) ring buffer and the two running sums the
rolling update needs, so live tickers never recompute history. Identical numbers
to the batch kernel; checkpointable.

```python
from fintech_wma import StreamingWMA

stream = StreamingWMA(window=20)
for tick in feed:
    value = stream.update(tick)      # None during warm-up, then the WMA
    if stream.ready:
        publish(value)

resumed = StreamingWMA.from_state_dict(stream.state_dict())
```

## Yahoo Finance use cases

Real-data demos, kept separate from the test path so CI never flakes:

- Unit tests run **offline** against a committed **synthetic** OHLCV fixture in
  the Yahoo schema (`Date,Open,High,Low,Close,Adj Close,Volume`).
- Live downloads are opt-in via the optional dependency (`yfinance` /
  `yahoo-finance2`).

```python
from fintech_wma import wma, load_close_series, fetch_close_series

closes = load_close_series("data.csv")            # offline, prefers "Adj Close"
wma(closes, window=20)

closes = fetch_close_series("AAPL", period="6mo")  # live (opt-in)
wma(closes, window=50)
```

> **Data note:** the committed fixtures are synthetic and exist only to exercise
> the load → WMA path. They are not real market observations.

## The mathematics

- **Definition:** `WMA_t = (Σ_{k=1}^{window} k · x_{t-window+k}) / (window(window+1)/2)`.
- **Rolling update:** the sum of weighted terms advances by
  `Δ = window · x_new − (sum of the old window)`, giving O(1) per step.
- **Bounds:** each WMA lies between the min and max of its window.
- **Window = 1:** the identity, `WMA_t = x_t`.
- **Finite lookback:** unlike the EMA, values older than `window` steps have
  exactly zero weight.

## Worked example (exact)

Window 3, weights `1, 2, 3`, denominator `6`. Input: `10, 13, 12, 15, 14, 18`.

| # | window | products | weighted sum | WMA | status |
|--:|---|---|--:|--:|---|
| 1 | 10 | — | — | `null` | warming |
| 2 | 10,13 | — | — | `null` | warming |
| 3 | 10,13,12 | 10,26,36 | 72 | `12` | ready |
| 4 | 13,12,15 | 13,24,45 | 82 | `41/3 = 13.6666…` | ready |
| 5 | 12,15,14 | 12,30,42 | 84 | `14` | ready |
| 6 | 15,14,18 | 15,28,54 | 97 | `97/6 = 16.1666…` | ready |

These exact values are the shared acceptance numbers asserted by **both**
language test suites.

## API reference

| Purpose | Python | TypeScript |
|---|---|---|
| Canonical linear WMA | `wma(values, window)` | `wma(values, window)` |
| Custom weights | `weighted_moving_average(values, weights)` | `weightedMovingAverage(values, weights)` |
| Linear weight vector | `linear_weights(window)` | `linearWeights(window)` |
| Streaming engine | `StreamingWMA(window)` | `new StreamingWMA(window)` |
| Yahoo (offline) | `load_close_series(src)` | `loadCloseSeries(path)` |
| Yahoo (live) | `fetch_close_series(symbol)` | `fetchCloseSeries(symbol)` |
| Errors | `WMAValidationError` | `WMAValidationError` |

## Edge cases & limitations

- **Lag:** less than the SMA, but a WMA still trails the source; it does not lead.
- **Warm-up:** no value until `window` observations exist.
- **Outlier echo:** an outlier's weight changes as it moves through the window
  (heaviest when newest), then drops out entirely after `window` steps.
- **Adjustment breaks:** keep one stable value basis; mixing raw and adjusted
  price history creates artificial jumps.
- **Missing data:** handle gaps upstream — this kernel rejects non-finite values.

## Testing

**Python** (34 tests; live Yahoo test deselected by default)

```bash
cd python && pip install -e ".[dev]" && pytest
```

**TypeScript** (24 tests, zero runtime dependencies)

```bash
cd typescript && npm install && npm test && npm run build
```

## Related algorithms

- `D07-F01-A01` — [SMA](https://github.com/IslamBaraka90/Fintech-SMA-Simple-Moving-Average-algorithm) (equal weights)
- `D07-F01-A02` — [EMA](https://github.com/IslamBaraka90/Fintech-EMA-Exponential-Moving-Average-algorithm) (exponential weights)
- `D07-F01-A07` — Hull MA (combines WMAs to cut lag)
- `D07-F02-A01` — MACD

Full index: **[Awesome FinTech Algorithms](https://github.com/IslamBaraka90/Fintech-Algorithms-Awesome)**.

## License

[MIT](./LICENSE) © The Fintech Builder. Part of the
[100 FinTech Algorithms](https://thefintechbuilder.com) library.
