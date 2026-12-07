"""Film path on a flat board: spindles, motor stands, rollers, gate cover. Original design. Units: mm.

Run in Blender after film_light.py and camera_rail.py. Board top is z = 0, the film plane
at the gate is x = 0, film runs along Y (feed at -Y, take-up at +Y).
"""
import bpy, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film_light as fl
import camera_rail as cr
from film_light import cyl, boolean, revolve, SCREW_XY
from camera_rail import block, hole, AXIS, NUT_D

# reels: VERIFY all four on your reels
REEL_D = 178.0          # 7 in
REEL_T = 13.0
REEL_BORE = 12.7
FELT = 2.0
KEY_W, KEY_H = 2.0, 1.2     # drive key that catches the notch in the reel's centre hole. VERIFY
CARRIER_T = 3.0             # keyed disc that rides on the take-up felt
# motors (17HE08-1004S): VERIFY
SHAFT_D, SHAFT_FLAT = 5.1, 4.6     # bore, and bore across the flat
SHAFT_L = 22.0
# drive wheel (to buy): VERIFY
DRIVE_D = 25.0
# layout (x, y)
FILM_X = -fl.CHANNEL_DEPTH
ROLLER_R = 8.0
GUIDE = (FILM_X - ROLLER_R, -70.0)
DRIVE = (FILM_X - DRIVE_D / 2, 70.0)
FEED = (-90.0, -170.0)
TAKEUP = (-90.0, 170.0)

PLATTER_Z = AXIS - REEL_T / 2 - FELT   # film is centred in the reel
DRIVE_FACE = 42.0                      # motor face heights
TAKEUP_FACE = 36.0
PINCH_X = FILM_X + ROLLER_R - DRIVE[0]  # pinch axis, from the motor axis
H = 5.2                                # half height of a roller


def roller(name, flanges):
    """Touches only the film edges: the middle 6.4 mm is cut back."""
    R, rec, f = ROLLER_R, ROLLER_R - 1, ROLLER_R + 2 if flanges else ROLLER_R
    p = [(1.7, -H), (f, -H), (f, -4.2), (R, -4.2), (R, -3.2), (rec, -3.2),
         (rec, 3.2), (R, 3.2), (R, 4.2), (f, 4.2), (f, H), (1.7, H)]
    if not flanges:
        p = [(1.7, -H), (R, -H), (R, -3.2), (rec, -3.2), (rec, 3.2), (R, 3.2), (R, H), (1.7, H)]
    return revolve(name, p, 64)


def post():
    """Guide roller post. M3 x 16 down through the roller into a nut slid in from the side."""
    p = cyl("guide_post", 12, 0, AXIS - H - 0.3)
    boolean(p, cyl("base", 30, 0, 4), "UNION")
    hole(p, 3.4, (0, 0, AXIS - H - 4), length=14)
    boolean(p, block("nut_slot", -2.9, 2.9, -3.4, 8, AXIS - H - 5.2, AXIS - H - 2.6), "DIFFERENCE")
    return p


def stand(name, face, x1):
    """Motor hangs under the top plate, shaft up. x1 = plate edge, from the motor axis."""
    s = block(name, -26, x1, -26, 26, face, face + 5)
    for y0 in (-25.8, 21.8):   # inset: flush faces break the boolean
        boolean(s, block("wall", -25.8, 22, y0, y0 + 4, 0, face + 0.5), "UNION")
    hole(s, 23, (0, 0, face), length=14)
    for x in (-15.5, 15.5):
        for y in (-15.5, 15.5):
            # one stepped cutter (two separate cuts leave a broken mesh): 3 mm counterbore, use M3 x 6
            screw = revolve("screw", [(0, -7), (1.7, -7), (1.7, 2), (3.25, 2), (3.25, 8), (0, 8)], 48)
            screw.location = (x, y, face)
            boolean(s, screw, "DIFFERENCE")
    if x1 > 26:          # pinch slide's lock screw (M3 x 10), nut under the plate
        hole(s, 3.4, (PINCH_X + 11.5, 0, face + 2.5), length=8)
        hole(s, NUT_D, (PINCH_X + 11.5, 0, face), length=5.2, sides=6)
    return s


def pinch_slide():
    """Sits on the drive stand. Push it toward the wheel, then tighten the screw."""
    z = DRIVE_FACE + 5
    s = block("pinch_slide", PINCH_X - 7, PINCH_X + 18, -7, 7, z, z + 4)
    assert z + 4 < AXIS - H, "pinch slide hits its roller"
    if AXIS - H - 0.3 > z + 4:
        boolean(s, cyl("boss", 8, z + 3, AXIS - H - 0.3, PINCH_X, 0), "UNION")
    hole(s, 3.4, (PINCH_X, 0, AXIS - H - 4), length=14)
    hole(s, NUT_D, (PINCH_X, 0, z), length=7.6, sides=6)     # nut up from underneath, for the roller screw
    for x in (PINCH_X + 10, PINCH_X + 13):
        hole(s, 3.4, (x, 0, z + 2), length=10)
    boolean(s, block("slot", PINCH_X + 10, PINCH_X + 13, -1.7, 1.7, z - 1, z + 5), "DIFFERENCE")
    return s


def spindle_top(part):
    """Platter for a felt washer, and the pin the reel turns on."""
    boolean(part, cyl("platter", 44, PLATTER_Z - 4, PLATTER_Z), "UNION")
    boolean(part, cyl("pin", REEL_BORE - 0.4, PLATTER_Z - 1, PLATTER_Z + FELT + REEL_T), "UNION")


HUB_Z = PLATTER_Z - CARRIER_T       # take-up platter sits lower: the carrier goes on top of the felt


def takeup_hub():
    """On the motor shaft. A felt washer on the platter drives the carrier, and can slip."""
    assert HUB_Z - 4 >= TAKEUP_FACE + 5 + 2, "hub platter rubs the stand"
    h = cyl("takeup_hub", 16, TAKEUP_FACE + 1.5, HUB_Z - 1)
    boolean(h, cyl("platter", 44, HUB_Z - 4, HUB_Z), "UNION")
    boolean(h, cyl("spigot", 8, HUB_Z - 1, TAKEUP_FACE + SHAFT_L + 1.5), "UNION")
    top = TAKEUP_FACE + SHAFT_L + 0.5
    bore = cyl("bore", SHAFT_D, TAKEUP_FACE, top)
    boolean(bore, block("flat", SHAFT_FLAT - SHAFT_D / 2, SHAFT_D, -SHAFT_D, SHAFT_D, 0, top + 1), "DIFFERENCE")
    boolean(h, bore, "DIFFERENCE")
    return h


def reel_carrier():
    """The reel locks onto this key; the carrier turns on the hub's spigot."""
    z = HUB_Z + FELT
    c = cyl("reel_carrier", 40, z, z + CARRIER_T)
    boolean(c, cyl("pin", REEL_BORE - 0.4, z + 1, z + CARRIER_T + REEL_T), "UNION")
    r = (REEL_BORE - 0.4) / 2
    boolean(c, block("key", r - 0.5, r + KEY_H, -KEY_W / 2, KEY_W / 2, z + 1.5, z + CARRIER_T + REEL_T - 1), "UNION")
    boolean(c, cyl("bore", 8.4, z - 1, TAKEUP_FACE + SHAFT_L + 2.5), "DIFFERENCE")
    return c


def feed_post():
    p = cyl("feed_post", 16, 0, PLATTER_Z - 1)
    boolean(p, cyl("base", 40, 0, 4), "UNION")
    spindle_top(p)
    return p


def gate_cover():
    """On the film face of the gate, held by the two upper screws."""
    c = block("gate_cover", 0, 2, -33, 33, AXIS - 18, AXIS + 33)
    boolean(c, block("relief", -1, 0.3, -34, 34, AXIS - 3.5, AXIS + 3.5), "DIFFERENCE")
    boolean(c, block("window", -1, 3, -4.5, 4.5, AXIS - 3.5, AXIS + 3.5), "DIFFERENCE")
    for y in (-SCREW_XY, SCREW_XY):
        hole(c, 3.4, (1, y, AXIS + SCREW_XY), "X", 8)
    return c


def copy_of(name, new, xy=(0, 0), z=0.0):
    o = bpy.data.objects[name].copy()
    o.data = o.data.copy()
    o.name = new
    fl.C.objects.link(o)
    o.location.x += xy[0]
    o.location.y += xy[1]
    o.location.z += z
    return o


def main():
    fl.C = fl.coll("Deck")
    printed = {
        "guide_post": (post(), GUIDE),
        "guide_roller": (roller("guide_roller", True), GUIDE),
        "pinch_roller": (roller("pinch_roller", False), (DRIVE[0] + PINCH_X, DRIVE[1])),
        "drive_stand": (stand("drive_stand", DRIVE_FACE, 42), DRIVE),
        "pinch_slide": (pinch_slide(), DRIVE),
        "takeup_stand": (stand("takeup_stand", TAKEUP_FACE, 26), TAKEUP),
        "takeup_hub": (takeup_hub(), TAKEUP),
        "reel_carrier": (reel_carrier(), TAKEUP),
        "feed_post": (feed_post(), FEED),
        "gate_cover": (gate_cover(), (0, 0)),
    }
    bpy.context.view_layer.update()
    for name, (p, _) in printed.items():
        assert fl.open_edges(p) == 0, name + " is not watertight"
        assert max(p.dimensions[:2]) <= 210, name + " does not fit the bed"
        fl.export(p, os.path.join(HERE, "print", name + ".stl"))
    for p, (x, y) in printed.values():
        p.location.x += x
        p.location.y += y
    for n in ("guide_roller", "pinch_roller"):
        printed[n][0].location.z = AXIS

    for name, (x, y) in (("ghost_reel_feed", FEED), ("ghost_reel_takeup", TAKEUP)):
        r = cyl(name, REEL_D, AXIS - REEL_T / 2, AXIS + REEL_T / 2, x, y)
        r.display_type = "WIRE"
    wheel = cyl("ghost_drive_wheel", DRIVE_D, AXIS - 4, AXIS + 4, *DRIVE)
    wheel.display_type = "WIRE"
    for n in ("ref_gate", "ref_cup", "rail_front", "rail_back", "gate_bracket", "camera_carriage",
              "lens_strap", "ghost_lens", "ghost_camera", "ghost_mount"):
        copy_of(n, "deck_" + n)

    # a full reel must clear everything that stands at film height
    for rx, ry in (FEED, TAKEUP):
        for x, y, r in ((*GUIDE, ROLLER_R + 2), (*DRIVE, DRIVE_D / 2), (DRIVE[0] + PINCH_X, DRIVE[1], ROLLER_R)):
            assert math.hypot(rx - x, ry - y) > REEL_D / 2 + r + 3, "reel hits the film path"
        assert abs(ry) - REEL_D / 2 > 40, "reel hits the lamp cup"
    assert PINCH_X - DRIVE_D / 2 > ROLLER_R - 1, "pinch roller cannot reach the wheel"

    for n in ("Super8", "Rail"):
        lc = bpy.context.view_layer.layer_collection.children.get(n)
        if lc:
            lc.hide_viewport = True
    return {n: [round(d, 1) for d in p.dimensions] for n, (p, _) in printed.items()}


if __name__ == "__main__":
    result = main()
