# Scanner app (Raspberry Pi)

Pi web UI and frame capture. Work in progress.

On Raspberry Pi OS (Bookworm):

    sudo apt install -y python3-picamera2 python3-opencv python3-numpy
    cd App
    python3 -m venv --system-site-packages .venv && .venv/bin/pip install -r requirements.txt
    .venv/bin/python -m app --config scanner.json

Or in one step: `bash App/install.sh` (packages, environment, Pico flash, start on boot), then `.venv/bin/python tools/check.py` to test the Pico, camera and disk.

Try the page with no hardware: `python -m app --sim`. Full test steps: [../docs/TESTING.md](../docs/TESTING.md).

Open `http://<pi-hostname>.local:8000`. There is no login, so only run it on a network you trust: anyone on the network can move the motors (and the light, if `light_control` is on) from the page or the console whenever no scan is running. Console moves are capped (20,000 steps and 15 s per move), and a move cannot be stopped from the app.
Each reel is saved to `scans/<name>/frames/` as aligned, uncropped PNGs, with `scan.json`. The device does not make a video: see "Encoding on a desktop" below.

A 50 ft reel is about 3,600 frames of about 20 MB PNGs, so roughly 70-80 GB: check free disk space before a scan.
The page shows the live gate with the target row, scan controls, camera settings (and the light slider when `light_control` is on), flagged frames, and a terminal at the bottom. The terminal lists every command sent to the controller (`→`), its reply (`←`), scan events such as nudges and winds (`●`) and errors (`✗`), and lets you type `ADVANCE`, `WIND`, `LIGHT` or `STATUS` yourself while no scan is running (type `help` for the arguments). It keeps the last 500 entries in memory; Clear only clears your view.
Light: by default the app treats the LED as fixed brightness (`"light_control": false` in `scanner.json`). It never sends `LIGHT`, the page hides the light slider, `LIGHT` console commands are refused with HTTP 400, and the test frame leaves the light alone: the LED is simply on whenever it is powered, so it stays lit after a scan and must be switched off at its supply. Power the LED before starting the app: the white balance is locked at launch, and with the default the app does not turn the light on first (this also applies to a dimmable LED while `light_control` stays false). For a dimmable LED with a matching firmware PWM output, set `"light_control": true`: the app then sets the light at start-up and at the start of a scan, turns it off when a scan ends or fails and when the app exits, and shows the slider.

Hardware numbers (steps per frame, motor rates, sprocket threshold) live in `scanner.json`; see `App/app/config.py` for every setting and its default.

## Encoding on a desktop

The Pi only collects frames. Copy `scans/<name>/` to a desktop and encode it there; a stronger CPU or a GPU is much faster than the Pi. Install `ffmpeg` (`brew install ffmpeg`, `sudo apt install ffmpeg`, or `winget install ffmpeg`), then:

    python tools/encode_reel.py scans/<name>

This writes `scans/<name>/reel.mp4` (H.264, 18 fps). It needs only Python 3 and ffmpeg. With `--encoder auto` (the default) it uses the first hardware encoder your ffmpeg offers (nvenc, videotoolbox, qsv, amf, vaapi) and, if that one fails to start, tries the next available hardware encoder and then the CPU encoder; it prints which one made the file. Useful options:

- `--encoder cpu|nvenc|videotoolbox|qsv|amf|vaapi` to force one (no fallback), `--codec hevc` for H.265, `--height 1080` for a smaller copy, `--output PATH`, `--fps N` (integer). Encoding goes to `reel.part.mp4` first and replaces `reel.mp4` only on success, so a failed run keeps an earlier file.
- `--quality N`: one number whose meaning depends on the encoder. `cpu`: CRF, lower is better, default 18. `nvenc`, `qsv`, `amf`, `vaapi`: quantizer, lower is better (defaults 19, 20, 18, 20). `videotoolbox`: 0-100, higher is better (default 65).
- `--list-encoders` shows what your ffmpeg offers and which one auto would pick. `--dry-run` prints the exact ffmpeg command and exits without encoding.
- Missing frames (a lost write) are listed in a warning; the video skips them.

What is tested: pytest checks the command building for every encoder and the CPU path's command, with no ffmpeg needed. Only these have been run, by hand, on one Mac with synthetic frames and never on a real scan: `libx264`, `libx265` and `h264_videotoolbox`. `hevc_videotoolbox` and every NVIDIA (nvenc), Intel (qsv), AMD (amf) and VAAPI encoder, for both H.264 and HEVC, have not been run. The default quality values for the hardware encoders are unverified, so check the first result by eye. If one fails, use `--encoder cpu`.

Without the tool, this ffmpeg command does the same for the CPU path, from inside the reel folder:

    ffmpeg -framerate 18 -start_number 0 -i frames/frame_%08d.png -vf scale=trunc(iw/2)*2:trunc(ih/2)*2 -c:v libx264 -preset slower -crf 18 -pix_fmt yuv420p reel.mp4
