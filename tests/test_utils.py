import numpy as np
import pytest

from src.utils import calculate_distance, clamp, map_value, draw_volume_bar


def test_distance():
    assert calculate_distance((0, 0), (3, 4)) == 5


def test_clamp():
    assert clamp(5, 0, 1) == 1
    assert clamp(-5, 0, 1) == 0
    assert clamp(0.3, 0, 1) == 0.3


def test_map_value():
    assert map_value(5, 0, 10, 0, 100) == pytest.approx(50)


def test_draw_volume_bar_draws_on_frame():
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    draw_volume_bar(frame, 50)
    assert frame.any()
