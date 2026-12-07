"""Find the film perforation and shift frames to line it up."""

import cv2
import numpy as np

# The search runs on a subsampled copy about this tall.
_SEARCH_HEIGHT = 760


def detect_sprocket(image, settings):
    """Centre (x, y) of the perforation in full-resolution pixels, or None."""
    height, width = image.shape[:2]
    step = max(1, height // _SEARCH_HEIGHT)
    strip = image[::step, : int(width * settings.sprocket_search_width) : step]

    # The lamp seen through the hole is bright in every channel; bright coloured
    # picture areas are not.
    mask = (strip.min(axis=2) >= settings.sprocket_threshold).astype(np.uint8)
    count, _, stats, centres = cv2.connectedComponentsWithStats(mask)

    want_w = settings.sprocket_width * width / step
    want_h = settings.sprocket_height * height / step
    best = None
    best_error = settings.sprocket_size_tolerance
    for i in range(1, count):  # label 0 is the background
        x, y, w, h, area = stats[i]
        # A blob cut off by the top, bottom or picture side has no true centre.
        if y == 0 or y + h == mask.shape[0] or x + w == mask.shape[1]:
            continue
        if area < settings.sprocket_min_fill * w * h:
            continue
        error = max(abs(w / want_w - 1), abs(h / want_h - 1))
        if error <= best_error:
            best, best_error = i, error

    if best is None:
        return None
    cx, cy = centres[best]
    return float(cx * step), float(cy * step)


def align_offset(centre, target):
    """Whole-pixel shift (dx, dy) that moves `centre` onto `target`."""
    return round(target[0] - centre[0]), round(target[1] - centre[1])


def shift_frame(image, dx, dy):
    """Copy of `image` moved right by dx and down by dy, black where uncovered."""
    dx, dy = round(dx), round(dy)
    height, width = image.shape[:2]
    out = np.zeros_like(image)
    if abs(dx) < width and abs(dy) < height:
        out[max(dy, 0) : height + min(dy, 0), max(dx, 0) : width + min(dx, 0)] = image[
            max(-dy, 0) : height + min(-dy, 0), max(-dx, 0) : width + min(-dx, 0)
        ]
    return out
