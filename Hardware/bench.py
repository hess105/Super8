"""Bench test for the Pico and the two motors, no Pi or camera needed.

    python3 Hardware/bench.py [port]      (port defaults to the first USB serial device)

Needs: pip install pyserial. Watch the motors and answer the prompts.
"""
import glob
import sys

import serial

STEPS_PER_FRAME = 164  # ponytail: copy of config default, edit if you calibrate
REEL_STEPS_PER_REV = 3200  # 200 full steps x 1/16 microstepping


def find_port():
    ports = sorted(glob.glob("/dev/tty.usbmodem*") + glob.glob("/dev/ttyACM*"))
    if not ports:
        sys.exit("no Pico found; pass the port as an argument")
    return ports[0]


def send(pico, line):
    pico.reset_input_buffer()
    pico.write((line + "\n").encode())
    reply = pico.readline().decode(errors="replace").strip()
    print("  %-22s -> %s" % (line, reply or "(timeout)"))
    return reply.startswith("OK")


def ask(question):
    return input("  %s [y/n] " % question).strip().lower().startswith("y")


def step(pico, line, question):
    ok = send(pico, line) and ask(question)
    if not ok:
        print("  FAIL: %s" % line)
    return ok


def motor(pico, name, cmd, frame_or_rev, hold):
    print("\n== %s motor (%s) ==" % (name, cmd))
    input("  Power off, connect ONLY the %s motor, power on (USB first, then 24 V). Enter to start." % name)
    results = [
        step(pico, "%s 200 500" % cmd, "Turned one way, slowly and smoothly?"),
        step(pico, "%s -200 500" % cmd, "Turned back the other way?"),
    ]
    for rate in (1000, 2000, 3000, 4000):
        results.append(step(pico, "%s 3200 %d" % (cmd, rate), "%d steps/s: smooth, no stall or stutter?" % rate))
    results.append(step(pico, "%s %d" % (cmd, frame_or_rev), "Count: exactly the expected travel?"))
    results.append(ask("After the move, is the shaft %s?" % ("held (resists turning)" if hold else "free (spins by hand)")))
    return all(results)


def main():
    pico = serial.Serial(sys.argv[1] if len(sys.argv) > 1 else find_port(), 115200, timeout=30)
    print("Serial check")
    if not send(pico, "STATUS"):
        sys.exit("Pico did not answer: check the USB data cable and that main.py is flashed")
    ok = {
        "film": motor(pico, "film", "ADVANCE", STEPS_PER_FRAME, hold=True),
        "reel": motor(pico, "reel", "WIND", REEL_STEPS_PER_REV, hold=False),
    }
    print("\nResult:", ", ".join("%s %s" % (k, "PASS" if v else "FAIL") for k, v in ok.items()))
    sys.exit(0 if all(ok.values()) else 1)


if __name__ == "__main__":
    main()
