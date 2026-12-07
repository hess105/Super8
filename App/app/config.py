import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Optional, Tuple


@dataclass
class Settings:
    # controller link
    serial_port: str = "/dev/ttyACM0"
    baudrate: int = 115200
    serial_timeout_s: float = 30.0
    output_dir: str = "scans"
    # film transport, in motor steps (calibrate on the machine)
    steps_per_frame: int = 164
    advance_rate: int = 2000
    # positioning the perforation after each advance (image pixels are full resolution)
    position_rate: int = 300
    position_steps_per_px: float = 0.07  # first estimate, re-measured while moving
    position_direction: int = -1  # 1 if a forward move takes the perforation down the image
    position_gain: float = 0.7
    position_tolerance_px: int = 60
    position_max_step: int = 50
    position_max_travel: int = 200
    position_max_moves: int = 12
    # take-up spool
    reel_steps_per_rev: int = 3200
    wind_rate: int = 1500
    frames_per_wind: int = 8
    frame_height_mm: float = 4.01
    film_thickness_mm: float = 0.15
    spool_inner_diameter_mm: float = 32.0
    # camera and light
    width: int = 4056
    height: int = 3040
    exposure_us: int = 2000
    gain: float = 1.0
    flip_vertical: bool = True
    light_percent: int = 100
    light_control: bool = False  # True only with a dimmable LED and matching firmware
    # sprocket detection
    sprocket_search_width: float = 0.3  # left fraction of the image searched
    sprocket_threshold: int = 230
    sprocket_width: float = 0.12  # fraction of image width
    sprocket_height: float = 0.23  # fraction of image height
    sprocket_size_tolerance: float = 0.35
    sprocket_min_fill: float = 0.8
    retries: int = 3
    max_consecutive_failures: int = 5
    # output
    png_compression: int = 2
    denoise: bool = False
    resize_to: Optional[Tuple[int, int]] = None

    @classmethod
    def load(cls, path):
        path = Path(path)
        if not path.exists():
            return cls()
        known = {f.name for f in fields(cls)}
        data = {k: v for k, v in json.loads(path.read_text()).items() if k in known}
        if isinstance(data.get("resize_to"), list):
            data["resize_to"] = tuple(data["resize_to"])
        return cls(**data)

    def save(self, path):
        Path(path).write_text(json.dumps(asdict(self), indent=2))
