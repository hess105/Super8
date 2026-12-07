# Testing protocol

Run the stages in order. Each lists the command and what a pass looks like. Stages A to C need no hardware. Stop at the first failing stage and fix it before moving on.

## A. Unit tests (laptop)

    cd App && python -m pytest -q

Pass: all tests pass. Rerun after any code change. They cover the protocol, motion profile, alignment, scan loop, runner, server and encoder command lines.

## B. Pico firmware on the PC (laptop)

`tests/test_pico_main.py` runs `Firmware/main.py` against a fake `machine` module. It checks:
- every reply (`STATUS`, `LIGHT`, `ADVANCE`, `WIND`, bad commands),
- STEP pulse counts on GPIO 2 (film) and GPIO 5 (reel),
- DIR levels for forward and backward,
- the film motor stays enabled after a move and the reel is released,
- on exit (Ctrl-C) both drivers are disabled and the LED is off.

This proves the logic, not the timing or the pins. The real timing is checked in stage E.

## C. Web page and scan loop, simulated (laptop)

    cd App && python -m app --sim

Open http://localhost:8000. A simulated Pico and camera stand in for the hardware, and the film frame pitch is slightly off so the scan has to nudge.

| Do | Pass |
|---|---|
| Open the page | "Idle" and "Connected"; preview shows a grey frame and a white hole |
| Test frame | the hole is found and the target row line appears |
| Start | frames count up, flagged stays 0, terminal shows `ADVANCE` and `WIND` lines and nudges |
| Pause, Resume, Stop | state changes; Stop ends as "done"; `sim_scans/reel1/` has frames and `scan.json` |
| Type `STATUS` in the terminal | reply `OK light=0` |
| Type `ADVANCE 999999` | refused (move too long) |

## D. Pi setup (needs the Pi, microSD, Pico on USB)

1. Flash Raspberry Pi OS Bookworm (64-bit) with the Pi Imager. Set the hostname, user and Wi-Fi in the imager. Enable SSH.
2. Install MicroPython on the Pico once: hold BOOTSEL, plug in, copy the `.uf2` from micropython.org.
3. On the Pi: `git clone <repo> && bash Super8/App/install.sh`. Answer `y` to start on boot.
4. `cd App && .venv/bin/python tools/check.py`

Pass: `Pico answers`, `Camera captures`, `Free disk space` all PASS. Failures and fixes:
- Pico FAIL: use a data USB cable (not charge-only); check `ls /dev/ttyACM*`; re-run `install.sh` to reflash.
- Camera FAIL: `libcamera-hello` must show a picture; reseat the ribbon cable.
- Open http://<hostname>.local:8000 from a laptop on the same network: the page loads and shows "Connected".

## E. Motors on perfboard (needs Pico, two TMC2209 drivers, motors, 24 V supply)

Do this before ordering more PCBs, because it confirms the pinout.

1. Wire per `Hardware/wiring.md`. Power order: Pico USB first, then 24 V. Never connect or disconnect a motor with 24 V on.
2. `python3 Hardware/bench.py` (needs `pip install pyserial`). It tests one motor at a time at 500 to 4000 steps/s.

Pass: every prompt answered `y`. Film shaft holds after a move; reel shaft is free.
Also check by hand: the driver gets hot only slowly; no skipped steps at your intended speed (2000 steps/s film, 1500 reel).
Note the top speed that never stalls.

## F. Camera, light and film (needs camera, lens, bulb, film)

Order: light on first, empty gate, then the app.

| Check | Pass |
|---|---|
| Live preview | sharp across the frame; no flicker bands at 2000 us exposure |
| Test frame with film in the gate | hole found; target row looks right |
| Calibrate `steps_per_frame` | 20 ADVANCE moves keep the hole within `position_tolerance_px` without nudges. Also set `position_direction`, `position_steps_per_px` and the `sprocket_width`/`sprocket_height` fractions from a real frame |
| 50-frame scan | 50 PNGs, 0 flagged, aligned frames overlay cleanly |
| Take-up | spool tension stays even for 200 frames; adjust `frames_per_wind` |

## G. PCB (needs the JLCPCB boards, parts)

1. Visual: no solder bridges; EN pull-ups, LEDs the right way round.
2. Power on with no modules: 24 V LED on; measure 24 V at the module sockets, 3V3 at the Pico.
3. Fit the Pico and drivers; repeat stage E on the board (`Hardware/bench.py`).

## H. Full reel

3 minute reel, about 3,000 frames. Pass: 3,000+ aligned frames, few or no flagged, `python App/tools/encode_reel.py scans/<name>` makes a playable MP4. Then the reel takes about 6 hours of scanning, so check free disk (70 to 80 GB per 50 ft reel) before starting.
