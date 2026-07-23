"""Canonical linearly weighted moving average kernels.

Faithful to the reference algorithm published at The Fintech Builder (topic
``D07-F01-A03``):

* :func:`wma` — the canonical linear WMA: within every full window the weights
  rise from ``1`` on the oldest observation to ``window`` on the newest, and the
  result is normalized by ``window(window+1)/2``. Uses an O(1)-per-step rolling
  update.
* :func:`weighted_moving_average` — a generalization to an arbitrary custom
  weight vector (SMA is all-equal weights, the linear WMA is ``1..window``).
* :func:`linear_weights` — the ``[1, 2, …, window]`` weight vector.

All reject missing / non-finite values, never mutate their inputs, and retain
full floating-point precision.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence

__all__ = [
    "WMAValidationError",
    "linear_weights",
    "wma",
    "weighted_moving_average",
]


class WMAValidationError(ValueError):
    """Raised when WMA input violates the canonical contract."""


def _require_finite_state(*values: float) -> None:
    if not all(math.isfinite(value) for value in values):
        raise WMAValidationError("calculation exceeded the finite floating-point range.")


def _finite_number(value: object, index: int, name: str = "values") -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise WMAValidationError(f"{name}[{index}] must be a finite number.")
    number = float(value)
    if not math.isfinite(number):
        raise WMAValidationError(f"{name}[{index}] must be a finite number.")
    return number


def _validate_window(window: int) -> None:
    if isinstance(window, bool) or not isinstance(window, int) or window < 1:
        raise WMAValidationError("window must be a positive integer.")


def linear_weights(window: int) -> list[int]:
    """Return the canonical linear weight vector ``[1, 2, …, window]``."""
    _validate_window(window)
    return list(range(1, window + 1))


def wma(values: Iterable[float], window: int) -> list[float | None]:
    """Return a trailing full-window linear WMA with ``None`` warm-up values.

    Within every ready window, weights increase from ``1`` on the oldest
    observation to ``window`` on the newest. The first ``window - 1`` outputs are
    ``None``. Uses the rolling identity
    ``weighted_sum -= window_sum; weighted_sum += window * incoming`` for O(1)
    updates while retaining full precision.
    """
    _validate_window(window)
    try:
        source = list(values)
    except TypeError as error:  # pragma: no cover - defensive
        raise WMAValidationError("values must be an iterable.") from error

    numbers = [_finite_number(value, index) for index, value in enumerate(source)]
    output: list[float | None] = [None] * min(window - 1, len(numbers))
    if len(numbers) < window:
        return output

    denominator = window * (window + 1) / 2.0
    window_sum = sum(numbers[:window])
    weighted_sum = sum(weight * value for weight, value in enumerate(numbers[:window], start=1))
    _require_finite_state(window_sum, weighted_sum)
    output.append(weighted_sum / denominator)

    for index in range(window, len(numbers)):
        incoming = numbers[index]
        outgoing = numbers[index - window]
        weighted_sum = weighted_sum - window_sum + window * incoming
        window_sum = window_sum + incoming - outgoing
        _require_finite_state(window_sum, weighted_sum)
        output.append(weighted_sum / denominator)

    return output


def weighted_moving_average(
    values: Iterable[float],
    weights: Sequence[float],
) -> list[float | None]:
    """Return a trailing WMA using an arbitrary custom weight vector.

    ``weights`` are applied oldest-to-newest within each trailing window of
    length ``len(weights)`` and normalized by their sum. This generalizes both
    the equal-weight SMA (``weights = [1] * n``) and the canonical linear WMA
    (``weights = linear_weights(n)``).
    """
    weight_list = [_finite_number(weight, index, "weights") for index, weight in enumerate(list(weights))]
    if not weight_list:
        raise WMAValidationError("weights must be a non-empty sequence.")
    weight_total = sum(weight_list)
    if weight_total == 0:
        raise WMAValidationError("weights must not sum to zero.")

    try:
        source = list(values)
    except TypeError as error:  # pragma: no cover - defensive
        raise WMAValidationError("values must be an iterable.") from error
    numbers = [_finite_number(value, index) for index, value in enumerate(source)]

    window = len(weight_list)
    output: list[float | None] = [None] * min(window - 1, len(numbers))
    for end in range(window, len(numbers) + 1):
        window_values = numbers[end - window : end]
        weighted = sum(weight * value for weight, value in zip(weight_list, window_values, strict=True))
        _require_finite_state(weighted)
        output.append(weighted / weight_total)
    return output
