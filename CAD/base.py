"""Bases for the scanner. Original design. Units: mm.

Each mounting part (rail halves, posts, motor stands) is printed in one piece with its own 10 mm base.
Link plates fill the gaps, and small splices recessed underneath join neighbours (M3 screw from the
top, nut in the splice). Run in Blender after film_deck.py. Base top is z = 0.
"""
import bmesh, bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import film_light as fl
import film_deck as fd
from film_light import boolean, box
import camera_rail as cr
from camera_rail import hole, NUT_D, TOP, AXIS, half, prism, block

T = 10.0                  # base thickness
RECESS, SPLICE_W = 4.0, 12.0
KEY_D = 3.6                # clears a 2.5 mm hex key (M3 socket head)
TOPS = {"drive_stand": (fd.DRIVE, fd.DRIVE_FACE, 42), "takeup_stand": (fd.TAKEUP, fd.TAKEUP_FACE, 26)}
SPLIT, END = 150.0, 345.0   # rail joint and far end: both rail pieces fit a 210 mm bed


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rail(x0, x1):
    yz = [(-25, -0.5), (25, -0.5), (25, 6), (half(6), 6), (half(TOP), TOP), (-half(TOP), TOP), (-half(6), 6), (-25, 6)]
    return prism("rail", yz, x0, x1)


def front():
    """Rail with the gate bracket built in, fixed at the film plane."""
    r = rail(0.01, SPLIT)
    boolean(r, block("backing", 0.02, 20, -22, 22, -1, AXIS - 20.02), "UNION")
    boolean(r, block("upright", 0, 4, -35, 35, -1.5, AXIS - 20), "UNION")
    for y in (-fl.SCREW_XY, fl.SCREW_XY):     # the gate's two lower screws (M3 x 16)
        hole(r, 3.4, (2, y, AXIS - fl.SCREW_XY), "X", 8)
    boolean(r, cradle(), "UNION")
    return r


def cradle():
    """Curved rest under the lamp cup, with a hex key tunnel to the splice screw below it."""
    c = block("cradle", -48, -32, -30, 30, -1, 40)
    hole(c, 2 * (fl.Ro + 0.4), (-40, 0, AXIS), "X", 20, sides=128)
    hole(c, 7.0, (-42, 26, 20), length=60)
    return c


def at(part, xy):
    part.location.x += xy[0]
    part.location.y += xy[1]
    return part


# name: (outline of the base, part printed on it, holes for wood screws)
PLATES = {
    "rail_front": ([(-50, -48), (0, -48), (0, -36), (SPLIT, -36), (SPLIT, 36), (-50, 36)], front,
                   [(-25, 0)] + [(x, y) for x in (60, 110) for y in (-31, 31)]),
    "rail_back": (rect(SPLIT, END, -36, 36), lambda: rail(SPLIT, END), [(x, y) for x in (200, 325) for y in (-31, 31)]),
    "guide_post": (rect(-45, 20, -92, -48), lambda: at(fd.post(), fd.GUIDE), [(12, -86), (12, -54)]),
    "feed_post": (rect(-120, -60, -200, -140), lambda: at(fd.feed_post(), fd.FEED),
                  [(x, y) for x in (-114, -66) for y in (-194, -146)]),
    "drive_stand": (rect(-50, 20, 36, 105), lambda: at(fd.stand("stand", fd.DRIVE_FACE, 42), fd.DRIVE),
                    [(14, 40), (14, 99), (-44, 99)]),
    "takeup_stand": (rect(-122, -62, 134, 208), lambda: at(fd.stand("stand", fd.TAKEUP_FACE, 26), fd.TAKEUP),
                     [(x, y) for x in (-117, -67) for y in (139, 202)]),
    "link_feed": (rect(-110, -45, -140, -60), None, [(-90, -100)]),
    "link_takeup": ([(-110, 58), (-50, 58), (-50, 104), (-70, 104), (-70, 134), (-110, 134)], None, [(-90, 100)]),
}
# each splice: screw in one plate, screw in its neighbour
SPLICES = [((SPLIT - 10, y), (SPLIT + 10, y)) for y in (-29, 29)] + \
          [((x, -58), (x, -38)) for x in (-38, -24)] + \
          [((x, 26), (x, 54)) for x in (-42, -14)] + \
          [((-55, y), (-35, y)) for y in (-71, -85)] + \
          [((x, -146), (x, -130)) for x in (-102, -78)] + \
          [((-60, y), (-44, y)) for y in (66, 86)] + \
          [((x, 126), (x, 154)) for x in (-100, -80)]
SPLICE_ENDS = [end for s in SPLICES for end in s]


def span(p, q):
    return round(math.dist(p, q)), (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.atan2(q[1] - p[1], q[0] - p[0])


def inside(outline, x, y):
    n = 0
    for (x1, y1), (x2, y2) in zip(outline, outline[1:] + outline[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            n += 1
    return n % 2 == 1


def owner(x, y):
    return [n for n, (o, _, _) in PLATES.items() if inside(o, x, y)]


def screw_hole(p, x, y):
    """3.4 through with a 6.5 head pocket 4 deep, as one cutter (two cuts can break the mesh)."""
    c = fl.revolve("screw", [(0, -T - 1), (1.7, -T - 1), (1.7, -4), (3.25, -4), (3.25, 3), (0, 3)], 48)
    c.location = (x, y, 0)
    boolean(p, c, "DIFFERENCE")


def plate(name, outline, part, wood):
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, y, -T)) for x, y in outline])
    up = bmesh.ops.extrude_face_region(bm, geom=[face])["geom"]
    bmesh.ops.translate(bm, vec=(0, 0, T), verts=[v for v in up if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])   # L-shaped faces upset the boolean
    p = fl.obj(name, bm)
    if part:
        top = part()
        top.location.z -= 0.02       # sink into the base so the two fuse
        boolean(top, p, "UNION")
        p = top
        p.name = name
    for x, y in wood:
        screw_hole(p, x, y)
    for a, b in SPLICES:
        length, mx, my, angle = span(a, b)
        if name in owner(*a) + owner(*b):
            boolean(p, box("recess", (length + SPLICE_W, SPLICE_W, 2 * RECESS), (mx, my, -T), angle), "DIFFERENCE")
    for x, y in SPLICE_ENDS:
        if owner(x, y) == [name]:
            screw_hole(p, x, y)                                  # head floor at -4: M3 x 6
            if name in TOPS:                                     # hex key hole through a motor stand's top
                (mx, my), face, x1 = TOPS[name]
                if -26 < x - mx < x1 and abs(y - my) < 26:
                    hole(p, KEY_D, (x, y, face + 2.5), length=9)
    return p


def splice(length):
    s = box(f"base_splice_{length}", (length + SPLICE_W - 0.4, SPLICE_W - 0.4, RECESS - 0.2),
            (0, 0, -T + (RECESS - 0.2) / 2))
    for x in (-length / 2, length / 2):
        hole(s, 3.4, (x, 0, -T), length=12)
        hole(s, NUT_D, (x, 0, -T), length=5.2, sides=6)
    return s


def main():
    fl.C = fl.coll("Base")
    # no two bases in the same place, and every splice bridges two different ones
    for i in range(-125, 361, 2):
        for j in range(-203, 211, 2):
            assert len(owner(i + 0.5, j + 0.5)) <= 1, f"bases overlap at {i},{j}"
    for a, b in SPLICES:
        assert len(owner(*a)) == len(owner(*b)) == 1 and owner(*a) != owner(*b), f"splice {a} {b}"

    assert END >= 200 + cr.LENS_L + cr.BOARD_TO_LENS + cr.BOARD_T + 9, "camera runs off the rail"
    plates = {n: plate(n, *spec) for n, spec in PLATES.items()}
    splices = {n: splice(n) for n in sorted({span(a, b)[0] for a, b in SPLICES})}
    bpy.context.view_layer.update()

    for p in list(plates.values()) + list(splices.values()):
        assert fl.open_edges(p) == 0, p.name + " is not watertight"
        w = [p.matrix_world @ v.co for v in p.data.vertices]
        assert max(max(c[i] for c in w) - min(c[i] for c in w) for i in (0, 1)) <= 205, p.name + " too big"
    for x, y in SPLICE_ENDS:
        p = plates[owner(x, y)[0]]
        hit, loc, *_ = p.ray_cast(p.matrix_world.inverted() @ Vector((x + 0.2, y + 0.2, 30)), Vector((0, 0, -1)))
        assert not hit or (p.matrix_world @ loc).z > 20, f"splice screw at {x},{y} is blocked in {p.name}"

    # file names come from the keys: Blender renames objects to name.001 when the bare part also exists
    for name, p in list(plates.items()) + [(f"base_splice_{n}", s) for n, s in splices.items()]:
        fl.export(p, os.path.join(HERE, "print", name + ".stl"))

    for old in ("gate_bracket", "rail_splice", "link_centre"):   # built into other pieces now
        path = os.path.join(HERE, "print", old + ".stl")
        if os.path.exists(path):
            os.remove(path)

    # preview: splices in place, and these shown in place of the bare parts
    for a, b in SPLICES:
        length, mx, my, angle = span(a, b)
        c = splices[length].copy()
        fl.C.objects.link(c)
        c.location.x, c.location.y, c.rotation_euler.z = mx, my, angle
    for s in splices.values():
        s.hide_set(True)
    for o in bpy.data.collections["Deck"].objects:
        if o.name.split(".")[0] in ("guide_post", "feed_post", "drive_stand", "takeup_stand",
                                    "deck_rail_front", "deck_rail_back", "deck_gate_bracket"):
            o.hide_set(True)
    return {"plates": list(plates), "splices": len(SPLICES), "lengths": sorted(splices)}


if __name__ == "__main__":
    result = main()
