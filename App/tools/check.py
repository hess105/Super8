"""Pi hardware check: python tools/check.py   (run from App/). Prints PASS or FAIL for each step."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.controller import Controller  # noqa: E402


def check(name, fn):
    try:
        detail = fn()
        print("PASS  %s%s" % (name, ": %s" % detail if detail else ""))
        return True
    except Exception as e:  # report everything, keep going
        print("FAIL  %s: %s" % (name, e))
        return False


def main():
    s = Settings.load(sys.argv[1] if len(sys.argv) > 1 else "scanner.json")
    results = []
    state = {}

    def pico():
        state["c"] = Controller.open(s)
        return "STATUS -> OK " + state["c"].status()

    def camera():
        from app.camera import Picamera2Camera

        state["cam"] = Picamera2Camera(s)
        frame = state["cam"].capture()
        return "%dx%d" % (frame.shape[1], frame.shape[0])

    def sprocket():
        from app.align import detect_sprocket

        centre = detect_sprocket(state["cam"].capture(), s)
        if centre is None:
            raise RuntimeError("no sprocket hole found (is film in the gate and the light on?)")
        return "hole at %d, %d" % centre

    def disk():
        import shutil

        free = shutil.disk_usage(".").free / 1e9
        if free < 100:
            raise RuntimeError("only %.0f GB free; a 50 ft reel needs 70-80 GB" % free)
        return "%.0f GB free" % free

    results.append(check("Pico answers over USB serial", pico))
    results.append(check("Camera captures a full-size frame", camera))
    if "cam" in state:
        results.append(check("Sprocket hole found (film in gate, light on)", sprocket))
    results.append(check("Free disk space", disk))
    print("\n%s" % ("ALL PASS" if all(results) else "SOME CHECKS FAILED"))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
