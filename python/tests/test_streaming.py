"""StreamingWMA must produce the exact same numbers as the batch kernel."""

import pytest

from fintech_wma import StreamingWMA, WMAValidationError, wma

SERIES = [10, 13, 12, 15, 14, 18, 11, 20, 9, 16]


def _assert_aligned(streamed, batch):
    assert len(streamed) == len(batch)
    for a, b in zip(streamed, batch):
        if a is None or b is None:
            assert a is b
        else:
            assert a == pytest.approx(b, abs=1e-12)


@pytest.mark.parametrize("window", [1, 2, 3, 4, 5])
def test_streaming_matches_batch(window):
    _assert_aligned(StreamingWMA(window=window).update_many(SERIES), wma(SERIES, window=window))


def test_ready_flag_and_value():
    stream = StreamingWMA(window=3)
    stream.update(10)
    assert not stream.ready and stream.value is None
    stream.update(13)
    stream.update(12)
    assert stream.ready and stream.value == pytest.approx(12.0)


def test_window_slides():
    stream = StreamingWMA(window=3)
    stream.update_many([10, 13, 12])
    assert stream.update(15) == pytest.approx(41 / 3)  # 10 evicted


def test_checkpoint_round_trip():
    stream = StreamingWMA(window=3)
    stream.update_many([10, 13, 12, 15])
    restored = StreamingWMA.from_state_dict(stream.state_dict())
    assert restored.update(14) == pytest.approx(stream.update(14), abs=1e-12)


def test_reset_clears_state():
    stream = StreamingWMA(window=2)
    stream.update_many([1, 2, 3])
    stream.reset()
    assert stream.count == 0 and stream.value is None


def test_rejects_non_finite_tick():
    stream = StreamingWMA(window=2)
    with pytest.raises(WMAValidationError):
        stream.update(float("nan"))
