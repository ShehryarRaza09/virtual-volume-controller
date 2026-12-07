import pytest

from src.gesture_recognizer import GestureRecognizer


def make(smoothing=1.0):
    # smoothing_factor=1.0 means "no lag": output equals the latest measurement
    return GestureRecognizer(min_distance=30, max_distance=200, smoothing_factor=smoothing)


def test_volume_is_zero_below_min_distance():
    assert make().calculate_volume_from_gesture((0, 0), (10, 0)) == 0.0


def test_volume_is_full_above_max_distance():
    assert make().calculate_volume_from_gesture((0, 0), (500, 0)) == 1.0


def test_volume_scales_linearly_between_limits():
    vol = make().calculate_volume_from_gesture((0, 0), (115, 0))  # halfway between 30 and 200
    assert vol == pytest.approx(0.5)


def test_smoothing_starts_from_first_measurement():
    rec = make(smoothing=0.1)
    # First frame must not be pulled toward 0 (that would mute the system briefly)
    assert rec.calculate_volume_from_gesture((0, 0), (500, 0)) == pytest.approx(1.0)


def test_smoothing_moves_gradually():
    rec = make(smoothing=0.5)
    rec.calculate_volume_from_gesture((0, 0), (500, 0))           # 1.0
    vol = rec.calculate_volume_from_gesture((0, 0), (10, 0))       # target 0.0
    assert vol == pytest.approx(0.5)


def test_gesture_info_advances_smoothing_once():
    rec = make(smoothing=0.5)
    rec.calculate_volume_from_gesture((0, 0), (500, 0))
    info = rec.get_gesture_info((0, 0), (10, 0))
    assert info["volume_normalized"] == pytest.approx(0.5)
    assert info["volume_percent"] == 50
    assert info["distance_pixels"] == 10


def test_reset_smoothing():
    rec = make(smoothing=0.1)
    rec.calculate_volume_from_gesture((0, 0), (500, 0))
    rec.reset_smoothing()
    assert rec.calculate_volume_from_gesture((0, 0), (10, 0)) == 0.0
