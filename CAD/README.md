# CAD

Parametric 3D design of the scanner: Blender scripts and printable STLs.

## render.py

Rebuilds every part and writes the pictures in `renders/`. Lens, camera, motors, bulb, lamp arm, reels, film, drive wheel and board are stand-ins for illustration.

## film_light.py

Film gate plate and bulb cup (A19 / E26 bulb), made in Blender. Open it in Blender's Text Editor and press Run Script: it rebuilds the parts and writes `print/film_gate.stl` and `print/bulb_cup.stl`.

Assembly: drop the bulb into the cup, base through the bottom tube, screw it into the lamp socket until the socket face meets the tube, then fix the gate plate on top with four M3 x 16 screws and four M3 nuts (push the nuts into the pockets at the back of the cup bosses). Use an LED bulb only (PETG preferred).

Print the gate with the film channel up, the cup standing on its tube with supports. **VERIFY** before printing the cup: bulb diameter, the neck width that rests on the hole (`HOLE_D`) and the distance from there to the socket face (`NECK`). The film channel width needs a test print with scrap film.

## camera_rail.py

Flat rail with the optical axis 59 mm above the table: a gate bracket, a camera carriage with a lens saddle, and a lens strap. Focus by sliding the carriage by hand and tightening its side screw. Run `film_light.py` first, then this in Blender.

Print: `camera_carriage` (with supports), `lens_strap`.

| Where | Screws | Nuts |
|---|---|---|
| Lock screw on carriage | 1 x M3 x 12 | 1 x M3 |
| Lens strap | 2 x M3 x 16 | 2 x M3 |
| Gate to cup: lower two pass through the bracket, upper two through the gate cover | 4 x M3 x 16 | 4 x M3 |
| HQ camera board to carriage | 4 x M2.5 x 14 or longer | 4 x M2.5 |

**VERIFY:** lens size (39 x 112 mm, from a retailer listing), `BOARD_TO_LENS`, `SADDLE_AT` (must land on a part of the lens that does not turn) and the slider clearance `CL`.

## film_deck.py

Film path on a flat board (positions below are built into `base.py`): feed post, guide roller, gate and cover, rubber drive wheel with pinch roller on motor 1, take-up hub and keyed reel carrier on motor 2. Run `film_light.py`, `camera_rail.py`, then this.

Print (posts and stands come from `base.py`): `guide_roller`, `pinch_roller`, `pinch_slide`, `takeup_hub`, `reel_carrier`, `gate_cover`.

Board positions in mm, x toward the camera from the film, y toward the take-up. Use a board about 550 x 520.

| Part centre | x | y |
|---|---|---|
| Feed post | -90 | -170 |
| Guide post | -8.3 | -70 |
| Drive motor shaft | -12.8 | 70 |
| Take-up motor shaft | -90 | 170 |
| Rail (starts at x = 0, runs toward +x) | 0 to 345 | 0 |

Hardware: motors to stands 8 x M3 x 6; rollers 2 x M3 x 16 with 2 nuts (guide: nut slides into the side of the post; pinch: nut pushes up into the underside of the slide; snug the screw only until the roller still spins); pinch slide 1 x M3 x 10 with 1 nut under the drive stand plate; gate cover uses the two upper gate screws (M3 x 16). To buy: rubber wheel (25 mm, 8 mm or wider, 5 mm bore) and two felt washers.

**Take-up drive:** the reel drops onto the key of `reel_carrier`, which sits on a felt washer on `takeup_hub`. The key turns the reel; the felt lets it slip so the film is never snatched. The feed side has no key.

**VERIFY:** the notch in your reel's centre hole (`KEY_W`, `KEY_H`), reel size, thickness and centre hole; motor shaft length and flat; drive wheel diameter.

## base.py

Run it last. It prints each mounting part in one piece with its own 10 mm base (`rail_front` also includes the gate bracket, a cradle under the lamp cup and the centre joining area), plus link plates and splices. These STL files replace the bare versions from the other scripts, so rerun `base.py` after running any of them.

Print: `rail_front`, `rail_back`, `guide_post`, `feed_post`, `drive_stand`, `takeup_stand` (with supports), `link_feed`, `link_takeup`, and the splices: 4 x `base_splice_16`, 6 x `base_splice_20`, 4 x `base_splice_28`.

Assembly: press an M3 nut into each end of a splice, set it in the slot under two neighbouring bases and screw down from the top: 28 x M3 x 6, 28 nuts. Do this **before fitting the motors**, because some screws sit under them (a hex key fits best). Then screw the bases to the wood with 24 small wood screws, 3 x 16 mm.

Order: join the splices and drive every wood screw **before fitting the lamp cup** (it covers four splice screws and one wood screw). Three splice screws sit under the motor stands: reach them with a 2.5 mm hex key through the small holes in the stand tops, before fitting the motors. Fit the motors before the take-up hub, which covers their screws.

## electronics_case.scad

Case for the driver PCB, Raspberry Pi 4, fuse holder and rocker switch. Open it in OpenSCAD (`brew install openscad`), then set `part` at the top:

| `part` | Shows |
|---|---|
| `base` | the tray with standoffs and wall openings |
| `lid` | the lid (vents over the drivers, LED holes, camera ribbon slot) |
| `both` | base and lid side by side, for printing |
| `assembly` | lid lifted, with ghosts of the PCB, drivers, Pi, fuse holder and switch |

Export STLs from OpenSCAD (F6, then F7) or from the command line:

    openscad -o base.stl -D 'part="base"' CAD/electronics_case.scad
    openscad -o lid.stl -D 'part="lid"' CAD/electronics_case.scad

The base is 193 x 95 x 43 mm outside, so it needs a bed of about 200 x 100 mm. Print with 3 or more walls, no supports.

**Layout.** Left bay: fuse holder and rocker switch on the left wall, plus a slot for the two motor cables. PCB in the middle, the 24 V jack facing the front wall. Pi on the right, turned 90 degrees: USB-C and micro HDMI on the right wall, USB and Ethernet on the back wall, microSD slot on the front wall. The Pico's USB cable leaves through a small slot in the back wall and plugs into a Pi USB port beside it.

**Sizes taken from the listings and drawings**
- Switch: mounting hole 19.2 x 13.2 mm. The wall is thinned to 1.5 mm around it so the snap-in clips grip.
- Fuse holder: thread 11.4 mm, head 14.7 mm, 32.5 mm long, 147 mm wires.
- 24 V jack (DC-005, 2.5 mm): body 9 x 11 x 13.5 mm, barrel hole centred 6.2 mm above the board. The PCB sits 0.5 mm from the front wall, and the wall is recessed to 1.5 mm around the opening so the plug barrel reaches the jack.
- Raspberry Pi 4: from the [official mechanical drawing](https://pip-assets.raspberrypi.com/categories/545-raspberry-pi-4-model-b/documents/RP-008343-DS-1-raspberry-pi-4-mechanical-drawing.pdf). Holes 58 x 49 at 3.5 mm. USB-C at 11.2 mm, micro HDMI at 26.0 and 39.5, audio jack at 53.5, camera (CSI) connector at 46.0 mm from the USB-C end, 22 mm long, 5.5 mm tall. USB 16 mm and Ethernet 13.5 mm tall.
- Printer: Anycubic i3 Mega, 210 x 210 mm bed. The base is 193 x 95 mm, so print the lid separately.
- Drivers: 8.5 mm sockets plus module and heatsink, about 20 mm tall, so the case has 26 mm of free height above the PCB.

**Still guessed (VERIFY):** the microSD slot opening, the screws (M3 self-tapping into 2.6 mm holes for the PCB and lid, M2.5 into 2.1 mm for the Pi), and the position of the motor header cables.

**Light pipes:** the LEDs are about 28 mm below the lid, so the lid holes need a short piece of clear 1.75 mm filament as a light pipe, or leave the LED leads long and bend them.
