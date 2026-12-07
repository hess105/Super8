# Bench jog tool. Copy to the Pico as main.py (with pins.py and motion.py), then talk to it over USB serial:
#   F 200        film motor +200 steps          F -200 1500   -200 steps at 1500 steps/s
#   R 200        reel motor                     FTO 0 / RTO 0 go to an absolute position
#   POS          show positions                 ZERO          set both positions to 0
#   OFF / ON     release / hold both drivers    HELP
import sys
import time

from machine import Pin

import pins
from motion import step_delays_us

PULSE_US = 3
DEFAULT_RATE = 800  # steps/s, gentle; raise it once the motor runs without stalling


class Motor:
    def __init__(self, step, direction, enable):
        self.step = Pin(step, Pin.OUT, value=0)
        self.dir = Pin(direction, Pin.OUT, value=0)
        self.en = Pin(enable, Pin.OUT, value=1)  # TMC2209 EN is active low
        self.pos = 0

    def move(self, steps, rate):
        self.dir.value(1 if steps > 0 else 0)
        self.en.value(0)
        for delay in step_delays_us(steps, rate):
            self.step.value(1)
            time.sleep_us(PULSE_US)
            self.step.value(0)
            time.sleep_us(max(delay - PULSE_US, 1))
        self.pos += steps


motors = {"F": Motor(pins.FILM_STEP, pins.FILM_DIR, pins.FILM_EN),
          "R": Motor(pins.REEL_STEP, pins.REEL_DIR, pins.REEL_EN)}


def handle(line):
    w = line.split()
    if not w:
        return None
    c = w[0].upper()
    if c == "POS":
        return "film=%d reel=%d" % (motors["F"].pos, motors["R"].pos)
    if c == "ZERO":
        for m in motors.values():
            m.pos = 0
        return "OK"
    if c in ("ON", "OFF"):
        for m in motors.values():
            m.en.value(0 if c == "ON" else 1)
        return "OK"
    if c == "SET":  # SET F STEP 1: hold one pin at a level so you can measure it with a meter
        getattr(motors[w[1].upper()], w[2].lower()).value(int(w[3]))
        return "OK"
    if c == "HELP":
        return "F|R <steps> [rate], FTO|RTO <pos> [rate], POS, ZERO, ON, OFF, SET F|R STEP|DIR|EN 0|1"
    rel = c in ("F", "R")
    if rel or c in ("FTO", "RTO"):
        m = motors[c[0]]
        n = int(w[1])
        rate = int(w[2]) if len(w) > 2 else DEFAULT_RATE
        if not 1 <= rate <= 4000 or abs(n) > 200000:
            return "ERR out of range (rate 1-4000, |steps| <= 200000)"
        m.move(n if rel else n - m.pos, rate)
        return "OK pos=%d" % m.pos
    return "ERR unknown, try HELP"


try:
    print("jog ready (HELP for commands)")
    while True:
        try:
            out = handle(sys.stdin.readline())
        except Exception as e:  # bad number, missing argument
            out = "ERR %s" % e
        if out:
            print(out)
finally:  # Ctrl-C or reflash: release both drivers
    for m in motors.values():
        m.en.value(1)
