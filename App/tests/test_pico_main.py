"""Runs Firmware/main.py on the PC with a fake `machine` module: checks what the Pico would do to its pins."""
import io
import runpy
import sys
import time
import types
from pathlib import Path

import pytest

MAIN = Path(__file__).parents[2] / "Firmware" / "main.py"


class Stop(BaseException):
    """Raised by the fake stdin when the scripted lines run out (stands in for Ctrl-C)."""


class Script(io.StringIO):
    def readline(self, *a):
        line = super().readline()
        if not line:
            raise Stop
        return line


def run_main(monkeypatch, lines):
    pins = {}
    log = []  # (pin number, value) for every write

    class Pin:
        OUT = 1

        def __init__(self, n, mode=None, value=0):
            self.n = n
            pins[n] = self
            self.v = value
            log.append((n, value))

        def value(self, v=None):
            if v is None:
                return self.v
            self.v = v
            log.append((self.n, v))

    class PWM:
        def __init__(self, pin):
            self.duty = None
            pwms.append(self)

        def freq(self, f):
            self.f = f

        def duty_u16(self, d):
            self.duty = d

    pwms = []
    machine = types.ModuleType("machine")
    machine.Pin, machine.PWM = Pin, PWM
    monkeypatch.setitem(sys.modules, "machine", machine)
    monkeypatch.setattr(time, "sleep_us", lambda us: None, raising=False)
    monkeypatch.syspath_prepend(str(MAIN.parent))
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdin", Script("".join(l + "\n" for l in lines)))
    monkeypatch.setattr(sys, "stdout", out)
    with pytest.raises(Stop):
        runpy.run_path(str(MAIN), run_name="__main__")
    monkeypatch.undo()
    return out.getvalue().splitlines(), log, pins, pwms[0]


def pulses(log, pin):
    return sum(1 for i in range(1, len(log)) if log[i] == (pin, 1) and log[i - 1] != (pin, 1))


def test_replies_and_pulse_counts(monkeypatch):
    replies, log, pins, led = run_main(monkeypatch, [
        "STATUS", "LIGHT 30", "STATUS", "ADVANCE 164", "WIND 100", "ADVANCE -50 1000", "FOO", "LIGHT 200", "ADVANCE"])
    assert replies == ["OK light=0", "OK", "OK light=30", "OK", "OK", "OK",
                       "ERR unknown command", "ERR percent out of range", "ERR usage: ADVANCE <steps> [rate]"]
    assert pulses(log, 2) == 164 + 50  # film STEP, GPIO 2
    assert pulses(log, 5) == 100  # reel STEP, GPIO 5


def test_direction_and_enable(monkeypatch):
    _, log, pins, _ = run_main(monkeypatch, ["ADVANCE 5", "ADVANCE -5", "WIND 5"])
    dirs = [v for n, v in log if n == 3][1:]  # film DIR, skip the initial 0
    assert dirs == [1, 0]
    # after the script ends (Ctrl-C) everything is off: drivers disabled (EN high), LED dark
    assert pins[4].v == 1 and pins[7].v == 1


def test_film_holds_reel_releases(monkeypatch):
    # stop after one move, but look at EN before the final cleanup by checking the write log
    _, log, _, _ = run_main(monkeypatch, ["ADVANCE 3"])
    film_en = [v for n, v in log if n == 4]
    assert film_en[:3] == [1, 0, 1]  # starts disabled, enabled for the move; cleanup disables
    _, log, _, _ = run_main(monkeypatch, ["WIND 3"])
    reel_en = [v for n, v in log if n == 7]
    assert reel_en[:3] == [1, 0, 1]  # released right after the move


def test_ends_safe(monkeypatch):
    _, _, pins, led = run_main(monkeypatch, ["LIGHT 100"])
    assert led.duty == 0 and pins[4].v == 1 and pins[7].v == 1
