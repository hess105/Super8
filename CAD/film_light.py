"""Film gate plate and bulb cup for the Super 8 scanner. Original design. Units: mm.

Run in Blender (Text Editor > Open > Run Script). Rebuilds the "Super8" collection
and writes the STLs to CAD/print/. Values marked VERIFY: measure, edit, run again.
"""
import bmesh, bpy, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))

# bulb (A19, E26)
BULB_D = 60.3        # widest glass. VERIFY
HOLE_D = 36.0        # neck of the bulb rests on this hole. VERIFY
NECK = 14.0          # tube below the dome, down to the face of the lamp socket. VERIFY
# cup
CUP_ID = 66.0
WALL = 3.0
RIM_Z = 50.0         # cup top above the dome centre: leaves about 10 mm between glass and gate
# film (Super 8)
FILM_W = 8.0
CHANNEL_W = FILM_W + 0.3   # VERIFY with a test print
CHANNEL_DEPTH = 0.3        # film is about 0.15 thick
WINDOW_X = 6.0             # along film travel (frame is 4.01)
WINDOW_Y = 7.0             # across the film: frame + sprocket hole, film rests on 0.5 at each edge
# plate and screws
PLATE = 76.0
PLATE_T = 4.0
SCREW_XY = 28.0            # screws at (+-28, +-28)
CLEAR_D = 3.4              # M3
NUT_AF = 5.8               # M3 nut pocket across the flats. VERIFY

Ri, Ro, r_hole = CUP_ID / 2, CUP_ID / 2 + WALL, HOLE_D / 2
r_neck = r_hole + 4
z_seat = -math.sqrt(Ri**2 - r_hole**2)
z_bottom = z_seat - NECK


def coll(name="Super8"):
    old = bpy.data.collections.get(name)
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o)
        return old
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


C = None


def obj(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    C.objects.link(o)
    return o


def revolve(name, profile, n=128):
    """Solid of revolution about Z from a closed (r, z) outline."""
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in profile]
             for a in (2 * math.pi * i / n for i in range(n))]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for j in range(len(profile)):
            k = (j + 1) % len(profile)
            bm.faces.new((a[j], b[j], b[k], a[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return obj(name, bm)


def box(name, size, at, rz=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj(name, bm)
    o.location, o.rotation_euler.z = at, rz
    return o


def cyl(name, d, z0, z1, x=0, y=0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=64, radius1=d / 2, radius2=d / 2, depth=z1 - z0)
    o = obj(name, bm)
    o.location = (x, y, (z0 + z1) / 2)
    return o


def boolean(target, tool, op):
    m = target.modifiers.new("b", "BOOLEAN")
    m.operation, m.object, m.solver = op, tool, "EXACT"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(tool)


def arc(R, a0, a1, n=24):
    return [(R * math.cos(a), R * math.sin(a)) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))]


def cup():
    outer = arc(Ro, -math.acos(r_neck / Ro), 0)
    inner = arc(Ri, 0, -math.acos(r_hole / Ri))
    profile = [(r_hole, z_bottom), (r_neck, z_bottom), *outer, (Ro, RIM_Z), (Ri, RIM_Z), *inner]
    c = revolve("bulb_cup", profile)
    corners = [(sx * SCREW_XY, sy * SCREW_XY) for sx in (-1, 1) for sy in (-1, 1)]
    for x, y in corners:  # screw bosses on the rim
        boss = cyl("boss", 11, RIM_Z - 12, RIM_Z, x, y)
        boolean(boss, cyl("trim", 2 * Ri + 0.2, 0, RIM_Z + 1), "DIFFERENCE")
        boolean(c, boss, "UNION")
    for x, y in corners:
        boolean(c, cyl("clear", CLEAR_D, RIM_Z - 13, RIM_Z + 1, x, y), "DIFFERENCE")
        bm = bmesh.new()   # nut pushes in from the back of the boss and stops 5 mm below the rim
        bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=NUT_AF / 3**0.5, radius2=NUT_AF / 3**0.5, depth=8)
        nut = obj("nut", bm)
        nut.location = (x, y, RIM_Z - 9)
        boolean(c, nut, "DIFFERENCE")
    for i in range(6):    # vent slots low in the dome
        a = i * math.pi / 3
        boolean(c, box("vent", (16, 4, 10), (30 * math.cos(a), 30 * math.sin(a), -18), a), "DIFFERENCE")
    return c


def gate():
    """Modelled where it sits: underside on the cup rim, film channel along X on top."""
    top = RIM_Z + PLATE_T
    g = box("film_gate", (PLATE, PLATE, PLATE_T), (0, 0, RIM_Z + PLATE_T / 2))
    boolean(g, box("channel", (PLATE + 2, CHANNEL_W, 2 * CHANNEL_DEPTH), (0, 0, top)), "DIFFERENCE")
    # groove under the picture, so the film rides only on its 0.5 mm edges
    boolean(g, box("groove", (PLATE + 2, WINDOW_Y, 4 * CHANNEL_DEPTH), (0, 0, top)), "DIFFERENCE")
    boolean(g, box("window", (WINDOW_X, WINDOW_Y, 20), (0, 0, top)), "DIFFERENCE")
    boolean(g, box("relief", (16, 16, 6), (0, 0, RIM_Z)), "DIFFERENCE")  # thins to 1 mm round the window
    for sx in (-1, 1):
        for sy in (-1, 1):
            boolean(g, cyl("hole", CLEAR_D, RIM_Z - 1, top + 1, sx * SCREW_XY, sy * SCREW_XY), "DIFFERENCE")
    return g


def bulb():
    """Rough A19 stand-in, resting on the hole. Not printed."""
    R = BULB_D / 2
    zc = RIM_Z - 10 - R
    globe = [(r, z + zc) for r, z in arc(R, math.pi / 2, -math.pi / 6)]
    b = revolve("bulb_ghost", [*globe, (r_hole - 0.1, z_seat), (13, z_bottom), (13, z_bottom - 27), (0, z_bottom - 27)])
    b.display_type = "WIRE"
    return b


def open_edges(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n = sum(not e.is_manifold for e in bm.edges)
    bm.free()
    return n


def export(o, path, flip=False):
    """STL with the part sitting on z = 0; flip puts the top face on the bed."""
    me = o.data.copy()
    me.transform(o.matrix_world)
    if flip:
        me.transform(__import__("mathutils").Matrix.Rotation(math.pi, 4, "X"))
    me.transform(__import__("mathutils").Matrix.Translation((0, 0, -min(v.co.z for v in me.vertices))))
    tmp = bpy.data.objects.new("export", me)
    C.objects.link(tmp)
    bpy.ops.object.select_all(action="DESELECT")
    tmp.select_set(True)
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    bpy.data.objects.remove(tmp)


def main():
    global C
    bpy.context.scene.unit_settings.scale_length = 0.001
    bpy.context.scene.unit_settings.length_unit = "MILLIMETERS"
    C = coll()
    for name in ("Cube", "Light", "Camera"):  # default objects: hidden, not deleted
        if name in bpy.data.objects:
            bpy.data.objects[name].hide_set(True)
    c, g, b = cup(), gate(), bulb()
    bpy.context.view_layer.update()

    assert open_edges(c) == 0 and open_edges(g) == 0, "part is not watertight"
    assert BULB_D < CUP_ID and HOLE_D > 27, "bulb or E26 base does not fit"
    assert WINDOW_Y < FILM_W < CHANNEL_W, "film edges are not supported"
    assert 2 * Ro <= PLATE, "plate narrower than the cup"

    os.makedirs(os.path.join(HERE, "print"), exist_ok=True)
    export(c, os.path.join(HERE, "print", "bulb_cup.stl"))
    export(g, os.path.join(HERE, "print", "film_gate.stl"))
    return {"cup_mm": [round(d, 1) for d in c.dimensions], "gate_mm": [round(d, 1) for d in g.dimensions]}


if __name__ == "__main__":
    result = main()
