import math
from types import SimpleNamespace

import pytest

from app.takeup import wind_steps

S = SimpleNamespace(
    reel_steps_per_rev=3200,
    frame_height_mm=4.01,
    film_thickness_mm=0.15,
    spool_inner_diameter_mm=32,
)


def test_empty_core_one_frame():
    expected = 4.01 / (math.pi * 32) * 3200
    assert wind_steps(0, 1, S) == pytest.approx(expected, rel=0.01)


def test_fuller_reel_needs_fewer_steps():
    assert wind_steps(3600, 100, S) < wind_steps(0, 100, S)


def test_single_frames_do_not_drift():
    assert sum(wind_steps(n, 1, S) for n in range(500)) == wind_steps(0, 500, S)


def test_nothing_to_add_and_bad_input():
    assert wind_steps(10, 0, S) == 0
    with pytest.raises(ValueError):
        wind_steps(0, -1, S)
