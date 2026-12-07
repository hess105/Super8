<div align="center">

# Super 8 Film Scanner

**A 3D printed, Raspberry Pi powered scanner for Super 8 film**

[Overview](#overview) &nbsp;•&nbsp; [The machine](#the-machine) &nbsp;•&nbsp; [Driver board](#driver-board) &nbsp;•&nbsp; [Getting started](#getting-started) &nbsp;•&nbsp; [Documentation](#documentation) &nbsp;•&nbsp; [License](#license)

<br>

<img src="CAD/renders/system.jpg" alt="The assembled scanner" width="900">

<sub>Render of the design, not a photo: the machine has not been printed or built yet.</sub>

</div>

<br><br>

## Overview

A Raspberry Pi 4 with the HQ camera captures each frame, while a Raspberry Pi Pico drives two TMC2209 stepper drivers: one advances the film, the other winds the take-up reel.

| Part | What it does |
|---|---|
| **Web app** | Live view, scan control, frame alignment and encoding |
| **Firmware** | MicroPython motor controller on the Pico |
| **Driver board** | KiCad board carrying the Pico and both motor drivers |
| **Printed parts** | Film gate, lamp cup, camera rail, film deck and bases |

<br><br>

## The machine

The reels lie flat on a wooden board. Film runs from the feed reel over a guide roller, through the gate, past a rubber drive wheel and onto the take-up reel. A household LED bulb sits in a cup behind the gate, and the camera and lens slide on a rail in front of it to focus.

<br>

| Top view | Film path |
|:---:|:---:|
| ![Top view](CAD/renders/top.jpg) | ![Gate, rollers and drive wheel](CAD/renders/film_path.jpg) |

<br>

<div align="center">
<img src="CAD/renders/section.jpg" alt="Cutaway: bulb in its cup, gate, lens and camera" width="800">
</div>

<br>

Printed parts are about 650 g of filament (estimate) plus the electronics case. Parts list, screws, assembly order and the sizes still to measure are in [CAD/README.md](CAD/README.md).

<br><br>

## Driver board

<div align="center">
<img src="Hardware/DriverBoard/board_connections.jpg" alt="Driver board with each connection labelled: motor headers and pinout, 24 V inputs, fuse, switch, Pico, drivers, LEDs and pull-up resistors" width="900">
</div>

<br>

### The fault

**This board revision has a fault:** each driver socket's two rows are 15.24 mm apart, but the TMC2209 modules need 12.7 mm.

<br>

<div align="center">
<img src="Hardware/DriverBoard/driver_spacing_issue.jpg" alt="Driver socket spacing fault" width="650">
</div>

<br>

### The workaround

**The drivers do fit** if both sockets of each driver are slanted slightly inward. Plug the driver into the two loose sockets first, put that assembly into the board, and solder the sockets while the driver holds them at the right angle.

<br>

<div align="center">
<img src="Hardware/DriverBoard/board_built.jpg" alt="The built board with drivers fitted" width="650">
<br><br>
<img src="Hardware/DriverBoard/board_side.jpg" alt="Side view of a driver with both sockets leaning inward" width="650">
</div>

<br>

More in [Hardware/DriverBoard](Hardware/DriverBoard/README.md).

<br><br>

## Getting started

Try the web app with a simulated camera and controller, no hardware needed:

```bash
cd App
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m app --sim
```

Then open <http://localhost:8000>. To install on the Raspberry Pi, see [App/README.md](App/README.md).

<br><br>

## Documentation

| Folder | Contents |
|---|---|
| [`App/`](App/README.md) | Pi web app: camera, frame alignment, scan runner, encoder |
| [`Firmware/`](Firmware/README.md) | Pico motor controller |
| [`Hardware/`](Hardware/README.md) | Wiring, parts list, KiCad driver board |
| [`CAD/`](CAD/README.md) | 3D design scripts and printable STLs |
| [`docs/`](docs/TESTING.md) | Testing protocol |

<br><br>

## License

`App/` and `Firmware/` are MIT. `Hardware/` and `CAD/` are not licensed yet. See [LICENSE](LICENSE).

<br><br>

## Inspired by

[Super8FilmScanner](https://github.com/stuartpittaway/Super8FilmScanner) by Stuart Pittaway.
