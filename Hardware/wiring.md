# Wiring

The [driver board](DriverBoard/README.md) makes these connections. `Firmware/pins.py` is the source of truth for pins.

## Pico pins

| Signal | GPIO | Pico pin |
|---|---|---|
| Film STEP / DIR / EN | 2 / 3 / 4 | 4 / 5 / 6 |
| Reel STEP / DIR / EN | 5 / 6 / 7 | 7 / 9 / 10 |
| Sensor (reserved) | 14 | 19 |
| LED PWM (unused) | 15 | 20 |

## Driver modules

- VS: 24 V through the fuse and switch, with 100 uF across VS and GND.
- VIO: Pico 3V3. Never connect 24 V here.
- MS1 and MS2: both to 3V3 for 1/16 microstepping.
- EN: active low, with a 10 k pull-up to 3V3 so the motors stay off until the firmware runs.

## Motors

Header order is B-, A-, B+, A+ (red, blue, green, black). Check the coil pairs on your motor with a meter.

## Power

- Power up: Pi and Pico first, then 24 V. Power down in reverse.
- Never connect or disconnect a motor with 24 V on.
- The Pi uses its own supply. The bulb runs from its own mains cord and nothing on the board connects to it.
