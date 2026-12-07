"""Take-up reel winding: how far to turn the reel as the roll grows."""

import math


def wind_steps(frames_on_spool, frames_to_add, settings) -> int:
    """Motor steps that wind `frames_to_add` more frames onto the reel.

    Each wrap makes the roll one film thickness bigger, so the film's side area
    (length * thickness) fills the ring between the core and the outer radius.
    """
    if frames_on_spool < 0 or frames_to_add < 0:
        raise ValueError("frame counts must not be negative")
    thickness = settings.film_thickness_mm
    core = settings.spool_inner_diameter_mm / 2

    def position(frames):
        length = frames * settings.frame_height_mm
        radius = math.sqrt(core * core + length * thickness / math.pi)
        return round((radius - core) / thickness * settings.reel_steps_per_rev)

    # Difference of rounded absolute positions: one-frame calls never drift.
    return position(frames_on_spool + frames_to_add) - position(frames_on_spool)
