"""Exactness and contract tests for the WMA kernels.

The worked-example values (12, 41/3, 14, 97/6) are the acceptance numbers
published with the source article and shared with the TypeScript suite.
"""

from fractions import Fraction

import pytest

from fintech_wma import (
    WMAValidationError,
    linear_weights,
    weighted_moving_average,
    wma,
)

WORKED = [10, 13, 12, 15, 14, 18]
EXPECTED = [None, None, Fraction(12), Fraction(41, 3), Fraction(14), Fraction(97, 6)]


def test_worked_example_is_exact():
    result = wma(WORKED, window=3)
    assert result[0] is None and result[1] is None
    for got, want in zip(result[2:], EXPECTED[2:]):
        assert got == pytest.approx(float(want), rel=0, abs=1e-12)


def test_linear_weights():
    assert linear_weights(4) == [1, 2, 3, 4]


def test_window_one_is_identity():
    assert wma([5, 7, 9], window=1) == [5.0, 7.0, 9.0]


@pytest.mark.parametrize("bad", [0, -1, 2.5, True, "3"])
def test_rejects_bad_window(bad):
    with pytest.raises(WMAValidationError):
        wma([1, 2, 3], window=bad)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), None, "x", True])
def test_rejects_non_finite(bad):
    with pytest.raises(WMAValidationError):
        wma([1, 2, bad, 4], window=2)


def test_warmup_and_short_series():
    assert wma([1, 2], window=3) == [None, None]
    out = wma(WORKED, window=4)
    assert out[:3] == [None, None, None]
    assert out[3] is not None


def test_does_not_mutate_input():
    values = [1.0, 2.0, 3.0, 4.0]
    snapshot = list(values)
    wma(values, window=2)
    assert values == snapshot


def test_newest_heavy_bias_vs_center():
    # A rising series: WMA is pulled toward the (larger) newest value, so it
    # exceeds the equal-weight center of the same window.
    values = [10, 20, 30]
    assert wma(values, window=3)[-1] == pytest.approx((10 + 40 + 90) / 6)  # 23.333…
    assert wma(values, window=3)[-1] > sum(values) / 3


def test_generalization_recovers_linear_wma():
    assert weighted_moving_average(WORKED, linear_weights(3)) == wma(WORKED, window=3)


def test_generalization_recovers_sma_with_equal_weights():
    equal = weighted_moving_average(WORKED, [1, 1, 1])
    manual = [None, None]
    for end in range(3, len(WORKED) + 1):
        manual.append(sum(WORKED[end - 3 : end]) / 3)
    assert equal == pytest.approx(manual)


def test_generalization_custom_weights():
    out = weighted_moving_average([2, 4, 6], [1, 0, 3])
    assert out == [None, None, pytest.approx((2 * 1 + 4 * 0 + 6 * 3) / 4)]


def test_generalization_rejects_empty_and_zero_sum():
    with pytest.raises(WMAValidationError):
        weighted_moving_average([1, 2, 3], [])
    with pytest.raises(WMAValidationError):
        weighted_moving_average([1, 2, 3], [1, -1])
