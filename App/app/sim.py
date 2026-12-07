"""Simulated Pico and camera, so the web page and the scan loop can be tried with no hardware.

    python -m app --sim

The film "moves" when ADVANCE is sent; the sprocket hole in the next frame follows. The real frame
pitch is a little longer than steps_per_frame, so the scan has to nudge, as it will on the machine.
"""
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Firmware"))
from protocol import ProtocolError, format_err, format_ok, parse_command  # noqa: E402

PITCH_STEPS = 170  # real frame pitch; the app assumes steps_per_frame (164 by default)
SPEEDUP = 20  # simulated moves take 1/20 of the real time


class SimFilm:
    def __init__(self, width=1200, height=900):
        self.w, self.h = width, height
        self.pos = 0
        self.light = 0
        self.exposure_us, self.gain = 2000, 1.0


class SimPort:
    """Looks like a pyserial port; answers like Firmware/main.py."""

    def __init__(self, film):
        self.film, self._reply = film, b""

    def reset_input_buffer(self):
        self._reply = b""

    def write(self, data):
        try:
            cmd = parse_command(data.decode("ascii"))
            if cmd[0] in ("ADVANCE", "WIND"):
                time.sleep(min(abs(cmd[1]) / cmd[2] / SPEEDUP, 1.0))
                if cmd[0] == "ADVANCE":
                    self.film.pos += cmd[1]
                reply = format_ok()
            elif cmd[0] == "LIGHT":
                self.film.light = cmd[1]
                reply = format_ok()
            else:
                reply = format_ok("light=%d" % self.film.light)
        except ProtocolError as e:
            reply = format_err(str(e))
        self._reply = (reply + "\n").encode()

    def readline(self):
        out, self._reply = self._reply, b""
        return out

    def close(self):
        pass


class SimCamera:
    def __init__(self, film):
        self.film = film

    def set_exposure(self, exposure_us, gain):
        self.film.exposure_us, self.film.gain = exposure_us, gain

    def lock_white_balance(self):
        pass

    def capture(self):
        f = self.film
        h, w = f.h, f.w
        img = np.zeros((h, w, 3), np.uint8)
        yy = np.linspace(90, 160, h, dtype=np.uint8)[:, None]
        img[:, int(w * 0.18):] = yy[:, :, None]  # grey picture area with a gradient
        cv2.putText(img, "SIM  pos=%d" % f.pos, (int(w * 0.25), int(h * 0.15)),
                    cv2.FONT_HERSHEY_SIMPLEX, h / 500, (255, 255, 255), 2)
        cy = int(h * 0.63 - (f.pos % PITCH_STEPS) * h / 600)
        hw, hh = w // 8, int(h * 0.217)
        cx = int(w * 0.0925)
        img[max(cy - hh // 2, 0):cy + hh // 2, cx - hw // 2:cx + hw // 2] = 255
        return cv2.flip(img, 0)  # raw frames are upside down; the app flips them (flip_vertical)

    def close(self):
        pass
