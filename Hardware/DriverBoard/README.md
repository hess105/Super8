# Motor driver board (KiCad)

Pico + two BigTreeTech TMC2209 V1.3 drivers for the film and reel motors. 2-layer through-hole board, 81 x 68.5 mm.

> **Known fault in this board revision:** the two rows of each driver socket (U2, U3) are 15.24 mm apart. StepStick modules such as the BTT TMC2209 use 12.7 mm, so they will not plug into straight sockets. Measure your module to confirm. The footprint, layout and fab files still have this fault.

![Driver socket spacing fault](driver_spacing_issue.jpg)

**Workaround (the drivers do fit):** slant both sockets of each driver slightly inward. Plug the driver into the two loose sockets first, put that assembly into the board, and solder the sockets while the driver holds them at the right angle.

![The built board with drivers fitted, and how the sockets are slanted](board_built.jpg)

![Side view of a driver with both sockets leaning inward](board_side.jpg)

## Files

| File | What it is |
|---|---|
| `super8_driver.kicad_pro` | KiCad project: open this |
| `super8_driver.kicad_sch` | Schematic |
| `super8_driver.kicad_pcb` | Board layout (routed, ground pour on both layers) |
| `s8.pretty/` | Custom footprint for the BTT module sockets (`fp-lib-table` points to it) |
| `super8_driver_fab.zip` | Gerber and drill files, ready to upload to JLCPCB |
| `fab/` | The same files, unzipped |
| `fit_check_1to1.pdf` | Print at 100% scale and hold parts against it before ordering |
| `super8_driver.pdf` | Schematic as PDF |

## What is on the board

- Pico (socketed), two driver modules (1x8 female sockets each).
- 24 V input by DC-005 jack (5.5 x 2.5 mm, centre positive) or screw terminal J6 (use one at a time), then fuse (F1), on/off switch (SW1), then the motor rail.
- Motor headers J2 (film), J3 (reel), pin order **B-, A-, B+, A+** = red, blue, green, black.
- UART/DIAG breakout headers J4 (film), J5 (reel): pins G, TX, RX, DG (DIAG).
- MS1/MS2 solder jumpers JP1-JP4 on the back, bridged to 3V3 (1/16 microstepping). Cut the bridge and bridge to GND to set a UART address.
- Status LEDs: 24 V rail and 3V3.

## Ordering on JLCPCB

2 layers, 81 x 68.5 mm, qty 5, 1.6 mm, HASL, 1 oz copper (2 oz if you want more margin on the 24 V traces). Upload `super8_driver_fab.zip` and check the preview.

## Before ordering

- Print `fit_check_1to1.pdf` at 100% and test-fit the jack, both screw terminals, the switch terminal, LEDs and driver modules. Footprints are KiCad library or photo dimensions, not your parts.
- Run the perfboard bench test first (`Hardware/bench.py`).
- The TMC2209 chip datasheet and BTT's own pinout have not been read. Pin order comes from the BTT photo and the standard StepStick layout. The middle pin of each module's top row is unidentified and left unconnected.
- Ground is a copper pour.
- 24 V traces are 0.8 mm wide (marginal at 2 A on 1 oz copper).
- Never connect or disconnect a motor with 24 V on. Power order: Pico USB first, then 24 V.
