"""Quickstart: linear WMA, streaming WMA, and custom weights.

Run:  python examples/quickstart.py
"""

from fintech_wma import StreamingWMA, linear_weights, weighted_moving_average, wma

prices = [10, 13, 12, 15, 14, 18]

# 1) Canonical linear WMA (weights 1..window, newest-heavy).
print("linear wma(window=3):", wma(prices, window=3))
print("weights            :", linear_weights(3))

# 2) The same numbers, one tick at a time (for live feeds).
stream = StreamingWMA(window=3)
print("streaming          :", [stream.update(p) for p in prices])

# 3) Generalize to any custom weight vector (oldest -> newest, auto-normalized).
print("custom [1,1,5]     :", weighted_moving_average(prices, [1, 1, 5]))
