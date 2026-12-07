from types import SimpleNamespace

import numpy as np
import pytest

from app.position import position_frame

S = SimpleNamespace(
    sprocket_search_width=0.3,
    sprocket_threshold=230,
    sprocket_width=0.12,
    sprocket_height=0.23,
    sprocket_size_tolerance=0.35,
    sprocket_min_fill=0.8,
    position_steps_per_px=0.5,
    position_direction=1,
    position_gain=0.7,
    position_tolerance_px=4,
    position_max_step=100,
    position_max_travel=400,
    position_max_moves=12,
)


class Film:
    """Fake scanner with backlash. px_per_step < 0 reverses the image direction."""

    def __init__(self, y, px_per_step=2.0, backlash=8, visible=True):
        self.y, self.px, self.backlash, self.visible = y, px_per_step, backlash, visible
        self.slack = backlash  # last motion was forward
        self.moves = []

    def move(self, steps):
        self.moves.append(steps)
        slack = min(max(self.slack + steps, 0), self.backlash)
        self.y += (steps - (slack - self.slack)) * self.px
        self.slack = slack

    def capture(self):
        image = np.zeros((760, 1014, 3), np.uint8)
        y = round(self.y)
        if self.visible:
            image[max(y - 87, 0) : max(y + 87, 0), 40:162] = 255
        return image


@pytest.mark.parametrize("start", [250, 520])
@pytest.mark.parametrize("px_per_step", [0.5, 2.0, 6.0])  # estimate is 2.0
def test_converges(start, px_per_step):
    film = Film(start, px_per_step)
    _, centre, ok = position_frame(film.capture, film.move, 380, S)
    assert ok and abs(centre[1] - 380) <= 4


def test_reversed_direction_setting():
    film = Film(300, px_per_step=-2.0)
    s = SimpleNamespace(**{**vars(S), "position_direction": -1})
    assert position_frame(film.capture, film.move, 380, s)[2]


def test_already_in_place():
    film = Film(381)
    assert position_frame(film.capture, film.move, 380, S)[2]
    assert film.moves == []


def test_missing_perforation_does_not_move():
    film = Film(300, visible=False)
    _, centre, ok = position_frame(film.capture, film.move, 380, S)
    assert (centre, ok, film.moves) == (None, False, [])


@pytest.mark.parametrize("px_per_step", [0.0, -0.1])  # jammed, wrong direction
def test_gives_up_within_limits(px_per_step):
    film = Film(250, px_per_step)
    assert not position_frame(film.capture, film.move, 380, S)[2]
    assert len(film.moves) <= S.position_max_moves
    assert sum(map(abs, film.moves)) <= S.position_max_travel
