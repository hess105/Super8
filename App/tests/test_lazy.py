import pytest
from fakes import FakeFilm
from fastapi.testclient import TestClient

from app import lazy
from app.camera import CameraError
from app.config import Settings
from app.controller import ControllerError
from app.lazy import Lazy
from app.runner import ScanRunner
from app.server import create_app


def missing():
    raise OSError("no such device")


def test_missing_device_reports_and_raises_then_recovers(monkeypatch):
    monkeypatch.setattr(lazy, "RETRY_S", 0)
    state = {"up": False}
    dev = Lazy(lambda: FakeFilm() if state["up"] else missing(), ControllerError, "Pico")
    assert "Pico not available" in dev.probe()
    with pytest.raises(ControllerError):
        dev.advance(10)
    state["up"] = True
    assert dev.probe() is None
    dev.advance(10)
    assert dev._obj.pos == 10


def test_unplugged_mid_use_reopens(monkeypatch):
    monkeypatch.setattr(lazy, "RETRY_S", 0)

    class Dev:
        def close(self):
            pass

        def advance(self, steps):
            try:
                raise OSError("unplugged")
            except OSError:
                raise ControllerError("advance: unplugged")

    dev = Lazy(Dev, ControllerError, "Pico")
    with pytest.raises(ControllerError):
        dev.advance(1)
    assert "unplugged" in dev.error and dev._obj is None
    assert dev.probe() is None  # next probe reopens


def test_page_still_works_without_hardware(tmp_path):
    runner = ScanRunner(Lazy(missing, ControllerError, "Pico"), Lazy(missing, CameraError, "Camera"),
                        Settings(output_dir=str(tmp_path)))
    client = TestClient(create_app(runner))
    st = client.get("/api/status").json()
    assert st["state"] == "idle" and "Pico not available" in st["hardware"]["pico"] and "Camera not available" in st["hardware"]["camera"]
    assert client.get("/api/preview.jpg").status_code == 502
    assert client.post("/api/console", json={"command": "STATUS"}).status_code == 502
    assert client.post("/api/scan/start", json={"name": "r1"}).status_code == 409
