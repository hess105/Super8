"""Renders of the assembled scanner, with stand-ins for the bought parts. Units: mm.

Run in Blender. It rebuilds every part, then writes JPGs to CAD/renders/. The bought parts
(lens, camera, motors, bulb, lamp arm, reels, film, drive wheel, board) are for illustration only.
"""
import bmesh, bpy, math, os, runpy, sys
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = "Render"


def build_parts():
    old = bpy.data.scenes.get(SCENE)
    if old:
        bpy.data.scenes.remove(old)
    for name in ("film_light", "camera_rail", "film_deck", "base"):
        for lc in bpy.context.view_layer.layer_collection.children:
            lc.hide_viewport = False
        for m in ("film_light", "camera_rail", "film_deck", "base"):
            sys.modules.pop(m, None)
        runpy.run_path(os.path.join(HERE, name + ".py"), run_name="__main__")
    bpy.context.view_layer.update()


def material(name, rgb, rough=0.55, metal=0.0, glow=0.0, alpha=1.0):
    m = bpy.data.materials.get("r_" + name) or bpy.data.materials.new("r_" + name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Emission Color"].default_value = (*rgb, 1)
    p.inputs["Emission Strength"].default_value = glow
    p.inputs["Alpha"].default_value = alpha
    return m


def main():
    build_parts()
    import film_light as fl
    import film_deck as fd
    import camera_rail as cr
    from film_light import cyl, revolve, boolean, box
    from camera_rail import block, AXIS

    scene = bpy.data.scenes.new(SCENE)
    for p in scene.render.bl_rna.properties:     # no file path or date inside the saved JPGs
        if p.identifier.startswith("use_stamp"):
            setattr(scene.render, p.identifier, False)
    fl.C = fl.coll("RenderStage")
    if fl.C.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(fl.C)
    bpy.context.view_layer.layer_collection.children[fl.C.name].hide_viewport = False
    scene.collection.children.link(fl.C)      # also stays in the working scene: booleans need that

    printed = material("printed", (0.045, 0.17, 0.30), 0.5)
    accent = material("accent", (0.85, 0.33, 0.05), 0.45)
    metal = material("metal", (0.6, 0.6, 0.62), 0.35, 1.0)
    black = material("black", (0.015, 0.015, 0.017), 0.4)
    rubber = material("rubber", (0.02, 0.02, 0.02), 0.9)
    pcb = material("pcb", (0.02, 0.22, 0.07), 0.5)
    wood = material("wood", (0.42, 0.25, 0.12), 0.7)
    film = material("film", (0.12, 0.045, 0.015), 0.25)
    hole_mat = material("perf", (0.85, 0.8, 0.7), 0.5)
    reel = material("reel", (0.55, 0.57, 0.6), 0.4, 0.6)
    glass = material("bulb", (1.0, 0.86, 0.62), 0.3, glow=2.2)
    felt = material("felt", (0.35, 0.02, 0.02), 1.0)

    def paint(o, m):
        o.data.materials.clear()
        o.data.materials.append(m)
        return o

    # printed parts, copied from the build scripts
    cutaway = {}
    for col in ("Base", "Deck"):
        for o in bpy.data.collections[col].objects:
            if o.hide_get() or "ghost" in o.name or o.type != "MESH":
                continue
            c = o.copy()
            c.data = o.data.copy()
            c.name = "r_" + o.name
            fl.C.objects.link(c)
            key = o.name.split(".")[0]
            paint(c, accent if key in ("guide_roller", "pinch_roller", "pinch_slide", "reel_carrier",
                                       "lens_strap", "gate_cover", "deck_camera_carriage",
                                       "deck_lens_strap", "deck_ref_gate") else printed)
            cutaway[key] = c

    board_top = -fl_base_t()
    paint(block("r_board", -215, 375, -285, 285, board_top - 18, board_top), wood)

    def along_x(name, d, x0, x1, mat, y=0.0, z=AXIS):
        o = cyl(name, d, 0, x1 - x0)
        o.location, o.rotation_euler.y = ((x0 + x1) / 2, y, z), math.pi / 2
        return paint(o, mat)

    # lens and camera
    xb = cr.WD_SHOWN + cr.LENS_L + cr.BOARD_TO_LENS
    along_x("r_lens", cr.LENS_D, cr.WD_SHOWN, cr.WD_SHOWN + cr.LENS_L, black)
    for a, b in ((6, 20), (40, 56), (92, 104)):
        along_x("r_ring", cr.LENS_D + 0.6, cr.WD_SHOWN + a, cr.WD_SHOWN + b, metal)
    along_x("r_front_glass", cr.LENS_D - 12, cr.WD_SHOWN - 0.4, cr.WD_SHOWN, material("lensglass", (0.05, 0.09, 0.2), 0.05, 0.8))
    along_x("r_mount", 34, xb - cr.BOARD_TO_LENS, xb, metal)
    paint(block("r_camera", xb, xb + cr.BOARD_T, -19, 19, AXIS - 19, AXIS + 19), pcb)

    # motors and drive wheel
    for (x, y), face in ((fd.DRIVE, fd.DRIVE_FACE), (fd.TAKEUP, fd.TAKEUP_FACE)):
        paint(block("r_motor", x - 21, x + 21, y - 21, y + 21, face - 23, face - 0.2), black)
        paint(block("r_motor_cap", x - 21.2, x + 21.2, y - 21.2, y + 21.2, face - 7, face - 0.4), metal)
        paint(cyl("r_shaft", 5, face, face + fd.SHAFT_L, x, y), metal)
    paint(cyl("r_drive_wheel", fd.DRIVE_D, AXIS - 4.5, AXIS + 4.5, *fd.DRIVE), rubber)
    paint(cyl("r_drive_hub", 9, AXIS - 5, AXIS + 5.5, *fd.DRIVE), metal)
    for (x, y), z in ((fd.FEED, fd.PLATTER_Z), (fd.TAKEUP, fd.HUB_Z)):
        paint(revolve("r_felt", [(7, z), (20, z), (20, z + fd.FELT), (7, z + fd.FELT)], 64), felt).location = (x, y, 0)

    # screw heads on the rollers
    for x, y in (fd.GUIDE, (fd.DRIVE[0] + fd.PINCH_X, fd.DRIVE[1])):
        paint(cyl("r_screw", 5.5, AXIS + fd.H, AXIS + fd.H + 3, x, y), metal)

    # reels: two flanges with windows, a hub and the wound film
    R = fd.REEL_D / 2

    def ring(name, r0, r1, z0, z1, xy):
        o = revolve(name, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], 128)
        o.location = (*xy, 0)
        return o

    def make_reel(xy, wound):
        bore = fd.REEL_BORE / 2
        for z in (AXIS - fd.REEL_T / 2, AXIS + fd.REEL_T / 2 - 1.2):
            f = ring("r_flange", bore, R, z, z + 1.2, xy)
            for i in range(3):
                a = i * 2 * math.pi / 3 + 0.4
                boolean(f, cyl("window", 50, z - 2, z + 4, xy[0] + 52 * math.cos(a), xy[1] + 52 * math.sin(a)), "DIFFERENCE")
            paint(f, reel)
        paint(ring("r_core", bore, 16, AXIS - 5.3, AXIS + 5.3, xy), reel)
        paint(ring("r_wound", 16, wound, AXIS - 4, AXIS + 4, xy), film)

    feed_r, take_r = 66.0, 38.0
    make_reel(fd.FEED, feed_r)
    make_reel(fd.TAKEUP, take_r)

    # film: reel -> guide roller -> gate -> drive wheel -> take-up reel
    def tangent(centre, r, point):
        """Point on the circle where a line from `point` touches it, on the +x side."""
        d = Vector(point) - Vector(centre)
        base, spread = math.atan2(d.y, d.x), math.acos(r / d.length)
        pts = [Vector(centre) + r * Vector((math.cos(a), math.sin(a))) for a in (base - spread, base + spread)]
        return max(pts, key=lambda p: p.x)

    leave_guide = (fd.FILM_X, fd.GUIDE[1])
    leave_drive = (fd.FILM_X, fd.DRIVE[1])
    path = [tangent(fd.FEED, feed_r, leave_guide), Vector(leave_guide), Vector(leave_drive),
            tangent(fd.TAKEUP, take_r, leave_drive)]

    def quad(name, a, b, z0, z1, mat):
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((p.x, p.y, z)) for p, z in ((a, z0), (b, z0), (b, z1), (a, z1))])
        return paint(fl.obj(name, bm), mat)

    for a, b in zip(path, path[1:]):
        quad("r_film", a, b, AXIS - 4, AXIS + 4, film)
        along = (b - a).normalized()
        side = Vector((along.y, -along.x)) * 0.05          # perforations, just proud of the film face
        for i in range(int((b - a).length / 4.234)):
            p = a + along * (i * 4.234 + 1) + side
            quad("r_perf", p, p + along * 0.9, AXIS + 2.4, AXIS + 3.5, hole_mat)

    # bulb in the cup, its socket and the bendable arm
    turn = Matrix.Rotation(math.pi / 2, 4, "Y")           # model +Z -> world +X
    shift = Matrix.Translation((-fl.PLATE_T - fl.RIM_Z, 0, AXIS))
    zc = fl.RIM_Z - 10 - fl.BULB_D / 2

    def lamp(name, profile, mat):
        o = revolve(name, profile, 96)
        o.data.transform(shift @ turn)
        return paint(o, mat)

    globe = [(r, z + zc) for r, z in fl.arc(fl.BULB_D / 2, math.pi / 2, -math.pi / 6)]
    lamp("r_bulb", [*globe, (fl.r_hole - 0.3, fl.z_seat), (13, fl.z_bottom), (0, fl.z_bottom)], glass)
    lamp("r_base", [(0, fl.z_bottom - 26), (13, fl.z_bottom - 26), (13, fl.z_bottom), (0, fl.z_bottom)], metal)
    lamp("r_socket", [(13.2, fl.z_bottom - 45), (20, fl.z_bottom - 45), (20, fl.z_bottom - 0.2), (13.2, fl.z_bottom - 0.2)], black)

    back = -fl.PLATE_T - fl.RIM_Z + fl.z_bottom - 45
    curve = bpy.data.curves.new("r_arm", "CURVE")
    curve.dimensions, curve.bevel_depth = "3D", 5
    spline = curve.splines.new("BEZIER")
    pts = [(back + 2, 0, AXIS), (-185, -30, 45), (-185, -75, board_top + 4)]
    spline.bezier_points.add(len(pts) - 1)
    for bp, p in zip(spline.bezier_points, pts):
        bp.co, bp.handle_left_type, bp.handle_right_type = p, "AUTO", "AUTO"
    arm = bpy.data.objects.new("r_arm", curve)
    fl.C.objects.link(arm)
    curve.materials.append(metal)
    paint(cyl("r_arm_foot", 34, board_top, board_top + 8, -185, -75), black)

    # electronics case at the back corner of the board
    for stl, dz in (("electronics_case_base", 0), ("electronics_case_lid", 43)):
        bpy.ops.wm.stl_import(filepath=os.path.join(HERE, "print", stl + ".stl"))
        o = bpy.context.object
        for col in o.users_collection:
            col.objects.unlink(o)
        fl.C.objects.link(o)
        lo = Vector(min(v.co[i] for v in o.data.vertices) for i in range(3))
        o.data.transform(Matrix.Translation((150 - lo.x, -250 - lo.y, board_top + dz - lo.z)))
        o.name = "r_" + stl
        paint(o, black if dz else printed)

    # studio
    world = bpy.data.worlds.new("r_world")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.75, 0.77, 0.8, 1)
    bg.inputs["Strength"].default_value = 0.55
    scene.world = world
    for rot, power in (((0.7, 0.35, 0), 2.6), ((-0.9, -0.5, 0), 1.0)):
        sun = bpy.data.lights.new("r_sun", "SUN")
        sun.energy, sun.angle = power, 0.3
        o = bpy.data.objects.new("r_sun", sun)
        o.rotation_euler = rot
        fl.C.objects.link(o)
    cam = bpy.data.cameras.new("r_cam")
    cam.clip_start, cam.clip_end = 1, 20000
    camera = bpy.data.objects.new("r_cam", cam)
    fl.C.objects.link(camera)
    scene.camera = camera
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1200
    scene.render.film_transparent = False
    scene.render.image_settings.file_format, scene.render.image_settings.quality = "JPEG", 85
    scene.view_settings.view_transform = "Standard"
    os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)

    def shot(name, eye, target, lens=60, ortho=None):
        camera.location = eye
        camera.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        cam.type, cam.lens = ("ORTHO" if ortho else "PERSP"), lens
        if ortho:
            cam.ortho_scale = ortho
        scene.render.filepath = os.path.join(HERE, "renders", name + ".jpg")
        bpy.ops.render.render(write_still=True, scene=scene.name)

    shot("system", (720, -720, 620), (50, 0, 0), 60)
    shot("top", (70, -0.01, 2000), (70, 0, 0), ortho=640)
    shot("film_path", (230, -170, 260), (-20, 10, 45), 55)

    # section through the lamp, gate and lens: cut away the near half
    knife = block("r_knife", -400, 400, -400, 0, -5, 300)
    knife.hide_render = knife.hide_viewport = True
    glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.5
    for o in list(fl.C.objects):
        if o.name.startswith(("r_deck_ref", "r_base.", "r_socket", "r_gate_cover")) or o.name == "r_base":
            m = o.modifiers.new("cut", "BOOLEAN")
            m.operation, m.object, m.solver = "DIFFERENCE", knife, "EXACT"
        if o.name.startswith(("r_flange", "r_core", "r_wound", "r_feed", "r_felt", "r_guide", "r_link",
                              "r_screw", "r_electronics", "r_film", "r_perf", "r_base_splice")):
            o.hide_render = True
    shot("section", (60, -1500, 200), (60, 0, 45), ortho=440)

    bpy.context.view_layer.layer_collection.children["RenderStage"].hide_viewport = True
    return sorted(os.listdir(os.path.join(HERE, "renders")))


def fl_base_t():
    import base
    return base.T


if __name__ == "__main__":
    result = main()
