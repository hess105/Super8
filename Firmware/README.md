# Pico firmware

MicroPython controller for the two steppers. The Pi sends one line over USB serial (`ADVANCE`, `WIND`, `LIGHT`, `STATUS`) and the Pico replies `OK` or `ERR`.

| File | What it does |
|---|---|
| `main.py` | Serial loop: read a line, parse, move a motor, reply |
| `protocol.py` | Command parser and replies (pure Python, tested on a PC) |
| `motion.py` | Trapezoid speed profile (pure Python, tested on a PC) |
| `pins.py` | GPIO numbers; the source of truth for the wiring |

Flash: `pip install mpremote`, then from this folder `mpremote cp protocol.py motion.py pins.py :` and `mpremote cp main.py :main.py`. Pin wiring is in [../Hardware/wiring.md](../Hardware/wiring.md).
