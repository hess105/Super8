"""Flat camera rail: gate bracket, hand-slid camera carriage, lens strap. Original design. Units: mm.

Run in Blender after film_light.py has written its STLs. Rebuilds the "Rail" collection
and writes STLs to CAD/print/. The film plane is x = 0, the camera looks toward -X.
"""
import bmesh, bpy, math, os, sys
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film_light as fl
from film_light import SCREW_XY, box, cyl, boolean, obj

# lens and camera
LENS_D, LENS_L = 39.0, 112.0   # from a retailer listing. VERIFY
BOARD_TO_LENS = 16.0           # board front face to lens rear (CS mount + C-CS ring). VERIFY
SADDLE_AT = 72.0               # saddle centre, measured forward from the board: a part that does not turn. VERIFY
SADDLE_W = 15.0
STRAP_Y = 26.0                 # strap screws: heads clear the arch
CRADLE_R = LENS_D / 2 + 0.5    # room for a strip of tape
CAM_HOLES = 30.0               # HQ camera: 30 x 30 pattern, M2.5
BOARD, BOARD_T = 38.0, 1.4
# rail
SECTION = 180.0                # two of these, fits a 210 mm bed
TOP = 14.0                     # rail height
AXIS = TOP + 45.0              # lens axis above the table
CL = 0.25                      # slider clearance per side. VERIFY with a test print
WD_SHOWN = 100.0               # lens front to film in the preview


def half(z):
    """Half width of the dovetail at height z."""
    return 12 + (z - 6) * 6 / 8


def prism(name, yz, x0, x1):
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x0, y, z)) for y, z in yz])
    top = bmesh.ops.extrude_face_region(bm, geom=[face])["geom"]
    bmesh.ops.translate(bm, vec=(x1 - x0, 0, 0), verts=[v for v in top if isinstance(v, bmesh.types.BMVert)])
    return obj(name, bm)


def block(name, x0, x1, y0, y1, z0, z1):
    return box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def hole(part, d, at, axis="Z", length=40.0, sides=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=d / 2, radius2=d / 2, depth=length)
    o = obj("hole", bm)
    o.location = at
    o.rotation_euler = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    boolean(part, o, "DIFFERENCE")


NUT_D = 5.8 / math.cos(math.pi / 6)   # M3 nut pocket, across corners


def slider(name, x0, x1):
    """Block that rides the dovetail, with an M3 lock screw pressing on the +Y flank."""
    s = block(name, x0, x1, -26, 26, 8, TOP + 5)
    channel = [(-half(5) - CL, 5), (half(5) + CL, 5), (half(TOP) + CL, TOP),
               (half(TOP) + CL, TOP + CL), (-half(TOP) - CL, TOP + CL), (-half(TOP) - CL, TOP)]
    boolean(s, prism("channel", channel, x0 - 1, x1 + 1), "DIFFERENCE")
    xm = (x0 + x1) / 2
    hole(s, 3.4, (xm, 21, 11), "Y", 14)
    boolean(s, block("nut_slot", xm - 2.9, xm + 2.9, 19, 21.8, 7, 11 + NUT_D / 2), "DIFFERENCE")
    return s


def rail(name, x0, joint_x, feet):
    yz = [(-25, 0), (25, 0), (25, 6), (half(6), 6), (half(TOP), TOP), (-half(TOP), TOP), (-half(6), 6), (-25, 6)]
    r = prism(name, yz, x0, x0 + SECTION)
    boolean(r, block("groove", joint_x - 30, joint_x + 30, -11, 11, -1, 5), "DIFFERENCE")
    x = joint_x + (15 if x0 >= joint_x else -15)
    for y in (-6, 6):
        hole(r, 3.4, (x, y, 7), length=20)
        hole(r, 6.5, (x, y, 10 + 5), length=10)          # head sits below the sliding face
    for y in (-20, 20):
        hole(r, 3.4, (feet, y, 3), length=10)            # to screw the rail to a board
    return r


def splice():
    s = block("rail_splice", SECTION - 29.7, SECTION + 29.7, -10.8, 10.8, 0, 5)
    for x in (SECTION - 15, SECTION + 15):
        for y in (-6, 6):
            hole(s, 3.4, (x, y, 2), length=20)
            hole(s, NUT_D, (x, y, 0), length=5.6, sides=6)
    return s


def gate_bracket():
    b = slider("gate_bracket", 0, 20)
    boolean(b, block("upright", 0, 4, -35, 35, TOP + 4, AXIS - 20), "UNION")
    for y in (-SCREW_XY, SCREW_XY):      # shares the gate's two lower screws (M3 x 16)
        hole(b, 3.4, (2, y, AXIS - SCREW_XY), "X", 8)
    return b


def carriage(xb):
    """xb = front face of the camera board."""
    xs = xb - SADDLE_AT
    wall_x = xb + BOARD_T + 4
    c = slider("camera_carriage", xs - SADDLE_W / 2, wall_x + 5)
    saddle = block("saddle", xs - SADDLE_W / 2, xs + SADDLE_W / 2, -30, 30, TOP + 4, AXIS)
    hole(saddle, 2 * CRADLE_R, (xs, 0, AXIS), "X", SADDLE_W + 2)
    for y in (-STRAP_Y, STRAP_Y):
        hole(saddle, 3.4, (xs, y, AXIS - 7), length=16)
        s = 1 if y > 0 else -1
        boolean(saddle, block("nut_slot", xs - 2.9, xs + 2.9, *sorted((y - s * 3.4, s * 31)), AXIS - 12, AXIS - 9.2), "DIFFERENCE")
    boolean(c, saddle, "UNION")
    wall = block("wall", wall_x, wall_x + 5, -BOARD / 2 - 1, BOARD / 2 + 1, TOP + 4, AXIS + BOARD / 2)
    boolean(c, wall, "UNION")
    ys = [(y, z) for y in (-CAM_HOLES / 2, CAM_HOLES / 2) for z in (AXIS - CAM_HOLES / 2, AXIS + CAM_HOLES / 2)]
    for y, z in ys:
        post = cyl("post", 5.5, -2.25, 2.25)
        post.location, post.rotation_euler.y = (wall_x - 1.75, y, z), math.pi / 2
        boolean(c, post, "UNION")
    # open middle for the parts and ribbon connector on the back of the board
    boolean(c, block("window", wall_x - 1, wall_x + 6, -11, 11, TOP + 5, AXIS + 11), "DIFFERENCE")
    for y, z in ys:
        hole(c, 2.8, (wall_x, y, z), "X", 20)
    return c


def strap(xs):
    R = CRADLE_R + 3
    a = [math.pi * i / 48 for i in range(49)]
    yz = [(R * math.cos(t), AXIS + R * math.sin(t)) for t in a] + \
         [(CRADLE_R * math.cos(t), AXIS + CRADLE_R * math.sin(t)) for t in reversed(a)]
    s = prism("lens_strap", yz, xs - 5, xs + 5)
    for side in (-1, 1):
        boolean(s, block("ear", xs - 5, xs + 5, *sorted((side * (CRADLE_R + 1), side * 30)), AXIS, AXIS + 4), "UNION")
    boolean(s, hole_tool := prism("bore", [(CRADLE_R * math.cos(t), AXIS + CRADLE_R * math.sin(t)) for t in
                                           (2 * math.pi * i / 96 for i in range(96))], xs - 6, xs + 6), "DIFFERENCE")
    for y in (-STRAP_Y, STRAP_Y):
        hole(s, 3.4, (xs, y, AXIS + 2), length=10)
    return s


def ghost(path, name, matrix):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.object
    for col in o.users_collection:
        col.objects.unlink(o)
    fl.C.objects.link(o)
    o.name = name
    o.data.transform(matrix)
    return o


def main():
    bpy.context.scene.unit_settings.scale_length = 0.001
    bpy.context.scene.unit_settings.length_unit = "MILLIMETERS"
    fl.C = fl.coll("Rail")
    xb = WD_SHOWN + LENS_L + BOARD_TO_LENS
    parts = {
        "rail_front": rail("rail_front", 0, SECTION, 40),
        "rail_back": rail("rail_back", SECTION, SECTION, 2 * SECTION - 10),
        "rail_splice": splice(),
        "gate_bracket": gate_bracket(),
        "camera_carriage": carriage(xb),
        "lens_strap": strap(xb - SADDLE_AT),
    }
    lens = cyl("ghost_lens", LENS_D, 0, LENS_L)
    lens.location, lens.rotation_euler.y = (WD_SHOWN + LENS_L / 2, 0, AXIS), math.pi / 2
    board = block("ghost_camera", xb, xb + BOARD_T, -BOARD / 2, BOARD / 2, AXIS - BOARD / 2, AXIS + BOARD / 2)
    ring = cyl("ghost_mount", 36, 0, BOARD_TO_LENS)
    ring.location, ring.rotation_euler.y = (xb - BOARD_TO_LENS / 2, 0, AXIS), math.pi / 2
    for g in (lens, board, ring):
        g.display_type = "WIRE"

    # the gate and cup, turned on their side: film runs along Y
    turn = Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Z")
    gate = ghost(os.path.join(HERE, "print", "film_gate.stl"), "ref_gate", turn)
    gate.location = (-fl.PLATE_T, 0, AXIS)
    cup = ghost(os.path.join(HERE, "print", "bulb_cup.stl"), "ref_cup", turn)
    cup.location = (-fl.PLATE_T - (fl.RIM_Z - fl.z_bottom), 0, AXIS)
    bpy.context.view_layer.update()

    for name, p in parts.items():
        assert fl.open_edges(p) == 0, name + " is not watertight"
        assert max(p.dimensions[:2]) <= 210, name + " does not fit the bed"
    for wd in (55, 200):        # carriage stays on the rail and clear of the gate bracket
        x = wd + LENS_L + BOARD_TO_LENS
        assert x - SADDLE_AT - SADDLE_W / 2 > 20 and x + BOARD_T + 9 < 2 * SECTION, f"no room at {wd} mm"
    assert fl.PLATE / 2 < AXIS - TOP - 5, "gate hits the bracket block"

    for name, p in parts.items():
        fl.export(p, os.path.join(HERE, "print", name + ".stl"))
    old = bpy.data.collections.get("Super8")
    if old:
        bpy.context.view_layer.layer_collection.children["Super8"].hide_viewport = True
    return {n: [round(d, 1) for d in p.dimensions] for n, p in parts.items()}


if __name__ == "__main__":
    result = main()
