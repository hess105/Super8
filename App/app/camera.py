import threading
import time


class CameraError(Exception):
    pass


LIVE_SIZE = (1332, 990)  # IMX477 binned mode: runs well above 30 fps, unlike the 10 fps full-size still mode
LIVE_FPS = 30


class Picamera2Camera:
    """Two modes: "still" (full size, for scans) and "live" (small, 30 fps, for the web page). Switching takes
    about a second, so a scan stays in still mode and the live view only runs while the scanner is idle."""

    def __init__(self, settings):
        from picamera2 import Picamera2

        self._settings = settings
        self._cam = Picamera2()
        self._lock = threading.RLock()
        self._controls = {"AeEnable": False, "ExposureTime": int(settings.exposure_us), "AnalogueGain": float(settings.gain)}
        self._mode = None
        self._use("still")

    def _use(self, mode):
        if mode == self._mode:
            return
        s = self._settings
        if self._mode:
            self._cam.stop()
        if mode == "still":
            # "RGB888" gives pixels in BGR order, which is what OpenCV expects
            config = self._cam.create_still_configuration(main={"size": (s.width, s.height), "format": "RGB888"})
        else:
            config = self._cam.create_video_configuration(main={"size": LIVE_SIZE, "format": "RGB888"},
                                                          controls={"FrameDurationLimits": (1000000 // LIVE_FPS,) * 2})
        self._cam.configure(config)
        self._cam.start()
        self._cam.set_controls(self._controls)
        for _ in range(3):  # the first frames after a switch still have the old exposure
            self._cam.capture_metadata()
        self._mode = mode

    def set_exposure(self, exposure_us, gain):
        with self._lock:
            self._controls.update(AeEnable=False, ExposureTime=int(exposure_us), AnalogueGain=float(gain))
            self._cam.set_controls(self._controls)

    def lock_white_balance(self):
        """Let auto white balance settle once under the scanner light, then freeze it."""
        with self._lock:
            self._use("still")
            self._cam.set_controls({"AwbEnable": True})
            time.sleep(2)
            gains = self._cam.capture_metadata()["ColourGains"]
            self._controls.update(AwbEnable=False, ColourGains=gains)  # kept so the live mode uses the same colours
            self._cam.set_controls(self._controls)

    def capture(self):
        with self._lock:
            self._use("still")
            return self._cam.capture_array("main")

    def capture_live(self):
        with self._lock:
            self._use("live")
            return self._cam.capture_array("main")

    def close(self):
        with self._lock:
            self._cam.stop()
            self._cam.close()
