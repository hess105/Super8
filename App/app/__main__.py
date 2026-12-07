import argparse

import uvicorn

from .camera import CameraError, Picamera2Camera
from .config import Settings
from .console import CommandLog
from .controller import Controller, ControllerError
from .lazy import Lazy
from .runner import ScanRunner
from .server import create_app


def main():
    parser = argparse.ArgumentParser(description="Super 8 scanner web app")
    parser.add_argument("--config", default="scanner.json")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--sim", action="store_true", help="simulated Pico and camera, no hardware needed")
    args = parser.parse_args()

    settings = Settings.load(args.config)
    log = CommandLog()
    if args.sim:
        from .sim import SimCamera, SimFilm, SimPort

        film = SimFilm()
        settings.flip_vertical = False
        settings.output_dir = "sim_scans"
        controller = Controller(SimPort(film), on_traffic=log.add)
        camera = SimCamera(film)
    else:
        # The page starts even if the Pico or camera is missing and shows what is wrong; both are retried every few seconds.
        def open_pico():
            pico = Controller.open(settings, on_traffic=log.add)
            if settings.light_control:
                pico.set_light(settings.light_percent)
            return pico

        def open_camera():
            try:
                cam = Picamera2Camera(settings)
            except Exception as e:  # no camera, wrong cable, picamera2 missing
                raise CameraError(e)
            cam.lock_white_balance()  # the LED must already be powered (with light_control false the app does not switch it on); empty gate
            return cam

        controller = Lazy(open_pico, ControllerError, "Pico")
        camera = Lazy(open_camera, CameraError, "Camera")
    runner = ScanRunner(controller, camera, settings, log=log)
    try:
        uvicorn.run(create_app(runner), host="0.0.0.0", port=args.port)  # LAN only, no auth in v1
    finally:  # the scan thread is a daemon: finish its writes and scan.json before exiting
        runner.shutdown()
        try:
            if settings.light_control:
                controller.set_light(0)
        except ControllerError:
            pass
        controller.close()
        camera.close()


if __name__ == "__main__":
    main()
