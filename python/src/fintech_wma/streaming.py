"""Stateful, streaming linearly weighted moving average.

:func:`~fintech_wma.core.wma` recomputes a whole series at once. Live systems
need an object holding a bounded window that accepts one observation at a time
and yields the *identical* numbers as the batch kernel.

``StreamingWMA`` keeps an O(window) ring buffer plus the two running sums the
canonical rolling update needs (``window_sum`` and ``weighted_sum``), so each
update is O(1). It returns ``None`` during warm-up and is checkpointable.
"""

from __future__ import annotations

from collections import deque
from typing import Any

from .core import WMAValidationError, _finite_number, _require_finite_state

__all__ = ["StreamingWMA"]


class StreamingWMA:
    """Online trailing linear WMA over a fixed window.

    Examples
    --------
    >>> stream = StreamingWMA(window=3)
    >>> [stream.update(x) for x in (10, 13, 12, 15)]
    [None, None, 12.0, 13.666666666666666]
    """

    def __init__(self, window: int) -> None:
        if isinstance(window, bool) or not isinstance(window, int) or window < 1:
            raise WMAValidationError("window must be a positive integer.")
        self.window = window
        self._denominator = window * (window + 1) / 2.0
        self._buffer: deque[float] = deque(maxlen=window)
        self._window_sum = 0.0
        self._weighted_sum = 0.0
        self._count = 0

    @property
    def count(self) -> int:
        """Total accepted observations since construction or reset."""
        return self._count

    @property
    def ready(self) -> bool:
        """``True`` once ``window`` observations have been accepted."""
        return len(self._buffer) == self.window

    @property
    def value(self) -> float | None:
        """Current WMA, or ``None`` until the window is full."""
        return self._weighted_sum / self._denominator if self.ready else None

    def update(self, value: float) -> float | None:
        """Accept one observation and return the trailing WMA (or ``None``)."""
        incoming = _finite_number(value, self._count)
        self._count += 1

        if len(self._buffer) < self.window:
            # Warm-up: append and grow the two sums directly.
            self._buffer.append(incoming)
            self._window_sum += incoming
            self._weighted_sum += len(self._buffer) * incoming
            _require_finite_state(self._window_sum, self._weighted_sum)
            return self.value

        # Full window: apply the canonical O(1) rolling update, then evict.
        outgoing = self._buffer[0]
        self._weighted_sum = self._weighted_sum - self._window_sum + self.window * incoming
        self._window_sum = self._window_sum + incoming - outgoing
        self._buffer.append(incoming)  # maxlen deque drops `outgoing`
        _require_finite_state(self._window_sum, self._weighted_sum)
        return self.value

    def update_many(self, values: object) -> list[float | None]:
        """Feed an iterable of observations, returning the per-step outputs."""
        try:
            iterator = iter(values)  # type: ignore[arg-type]
        except TypeError as error:
            raise WMAValidationError("values must be an iterable.") from error
        return [self.update(value) for value in iterator]

    def reset(self) -> None:
        """Clear all state back to a fresh warm-up."""
        self._buffer.clear()
        self._window_sum = 0.0
        self._weighted_sum = 0.0
        self._count = 0

    def state_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable checkpoint of full-precision state."""
        return {"window": self.window, "buffer": list(self._buffer), "count": self._count}

    @classmethod
    def from_state_dict(cls, checkpoint: dict[str, Any]) -> "StreamingWMA":
        """Rebuild a stream from a :meth:`state_dict` checkpoint."""
        instance = cls(window=int(checkpoint["window"]))
        for value in checkpoint["buffer"]:
            number = float(value)
            instance._buffer.append(number)
        instance._window_sum = float(sum(instance._buffer))
        instance._weighted_sum = float(
            sum(weight * item for weight, item in enumerate(instance._buffer, start=1))
        )
        instance._count = int(checkpoint["count"])
        return instance
