"""Nudge the film until the perforation sits at its target height."""

from app.align import detect_sprocket


def position_frame(capture, move, target_y, settings):
    """Return (image, centre, ok) after bringing the perforation to `target_y`.

    Assumes a positive `move` shifts the perforation towards larger y (down the
    image) when `position_direction` is 1, and towards smaller y when it is -1.
    `position_steps_per_px` is only a first estimate: it is re-measured from each
    move in an unchanged direction (a reversal is distorted by backlash), and the
    step is doubled while the film does not respond at all.

    Never moves without a visible perforation, and is bounded both in number of
    moves and in total steps travelled.
    """
    image = capture()
    centre = detect_sprocket(image, settings)
    steps_per_px = settings.position_steps_per_px
    boost = 1
    last_sign = 0
    travel = 0

    for _ in range(settings.position_max_moves):
        if centre is None:
            break
        error = target_y - centre[1]
        if abs(error) <= settings.position_tolerance_px:
            break

        size = abs(error) * steps_per_px * settings.position_gain * boost
        size = min(
            max(1, round(size)),
            settings.position_max_step,
            settings.position_max_travel - travel,
        )
        if size <= 0:
            break
        travel += size
        sign = 1 if error > 0 else -1
        move(sign * settings.position_direction * size)

        previous_y = centre[1]
        image = capture()
        centre = detect_sprocket(image, settings)
        if centre is None:
            break
        moved = (centre[1] - previous_y) * sign
        if moved < 1:
            boost = min(boost * 2, 16)
        else:
            boost = 1
            # A reversal loses steps to backlash, so it may only lower the
            # estimate (an overshoot is real), never raise it.
            measured = size / moved
            if sign == last_sign or measured < steps_per_px:
                steps_per_px = measured
        last_sign = sign

    ok = centre is not None and abs(target_y - centre[1]) <= settings.position_tolerance_px
    return image, centre, ok
