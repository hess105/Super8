from types import SimpleNamespace

import numpy as np
import pytest

from app.align import align_offset, detect_sprocket, shift_frame

S = SimpleNamespace(
    sprocket_search_width=0.3,
    sprocket_threshold=230,
    sprocket_width=0.12,
    sprocket_height=0.23,
    sprocket_size_tolerance=0.35,
    sprocket_min_fill=0.8,
)


def frame(*blobs, height=3040, width=4056, level=60):
    """Grey frame with white rectangles given as (cx, cy, w, h)."""
    image = np.full((height, width, 3), level, np.uint8)
    for cx, cy, w, h in blobs:
        image[cy - h // 2 : cy + h // 2, cx - w // 2 : cx + w // 2] = 255
    return image


PERF = (400, 1500, 486, 700)


@pytest.mark.parametrize("height,width", [(3040, 4056), (760, 1014)])
def test_finds_centre(height, width):
    k = width / 4056
    blob = tuple(int(v * k) for v in PERF)
    found = detect_sprocket(frame(blob, height=height, width=width), S)
    assert found == pytest.approx((blob[0], blob[1]), abs=4)


def test_ignores_bright_picture_areas():
    image = frame(PERF, (2500, 1500, 900, 900), (300, 500, 100, 100))
    image[2200:2900, 100:586] = (255, 255, 120)  # right size but coloured
    assert detect_sprocket(image, S) == pytest.approx((400, 1500), abs=4)


@pytest.mark.parametrize(
    "image",
    [
        frame(level=0),
        frame(level=255),
        frame((400, 1500, 100, 100)),  # too small
        frame((600, 1500, 1000, 700)),  # too wide
        frame((400, 100, 486, 200)),  # cut off at the top
    ],
)
def test_rejects(image):
    assert detect_sprocket(image, S) is None


def test_rejects_wrong_shape():
    image = frame()
    image[1150:1850, 157:300] = 255  # L shape with the right bounding box
    image[1700:1850, 157:643] = 255
    assert detect_sprocket(image, S) is None


def test_align_and_shift():
    image = np.arange(4 * 5 * 3, dtype=np.uint8).reshape(4, 5, 3)
    original = image.copy()
    assert align_offset((10.2, 20), (13, 18)) == (3, -2)

    out = shift_frame(image, 2, -1)
    assert np.array_equal(out[:3, 2:], image[1:, :3])
    assert not out[3].any() and not out[:, :2].any()
    assert np.array_equal(shift_frame(image, 0, 0), image)
    for dx, dy in [(5, 0), (0, -4), (-99, 99)]:
        assert not shift_frame(image, dx, dy).any()
    assert np.array_equal(image, original)
