import threading
import time

RETRY_S = 5  # how often a missing device is tried again


class Lazy:
    """Stands in for a device that may not be connected yet: opens it on first use and retries every RETRY_S,
    so the web app starts and reports the problem instead of crashing. Calls raise err_cls while it is missing."""

    def __init__(self, opener, err_cls, name):
        self._opener, self._err, self._name = opener, err_cls, name
        self._obj = None
        self._retry_at = 0.0
        self._lock = threading.Lock()  # two requests must not open the camera at once
        self.error = None

    def probe(self):
        """Try to connect if missing. Returns None when the device is up, else the reason it is not."""
        with self._lock:
            if self._obj is None and time.monotonic() >= self._retry_at:
                try:
                    self._obj, self.error = self._opener(), None
                except Exception as e:  # any failure to open: no device, no permission, busy, not installed
                    self.error = "%s not available: %s" % (self._name, e)
                    self._retry_at = time.monotonic() + RETRY_S
            return None if self._obj is not None else self.error

    def _drop(self, reason):
        with self._lock:
            try:
                self._obj.close()
            except Exception:
                pass
            self._obj, self.error, self._retry_at = None, "%s not available: %s" % (self._name, reason), 0.0

    def __getattr__(self, attr):
        if self.probe():
            raise self._err(self.error)
        member = getattr(self._obj, attr)
        if not callable(member):
            return member

        def call(*args, **kwargs):
            try:
                return member(*args, **kwargs)
            except self._err as e:
                if isinstance(e.__context__, OSError):  # unplugged mid-use: reopen on the next call
                    self._drop(e)
                raise

        return call

    def close(self):
        if self._obj is not None:
            self._obj.close()
