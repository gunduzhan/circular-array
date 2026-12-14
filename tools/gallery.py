"""Generate editable sample projects and render their previews with Blender."""

import bpy
import sys
from pathlib import Path
from mathutils import Vector
from math import sin, cos, tau

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from circular_array.builder import attach  # noqa: E402
from circular_array.compat import write, binding  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1 :]
kind = args[0]
scene = bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 16 if "anim" not in args else 4
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x, scene.render.resolution_y = (1200, 900) if "anim" not in args else (560, 420)
scene.render.image_settings.file_format = "PNG"
scene.render.fps = 12
scene.frame_end = 48
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = bpy.data.worlds.new("Softbox")
scene.world.color = (0.22, 0.28, 0.36)
materials = {}


def finish(obj, name, color, bevel=0.025, metallic=0.45):
    obj.name = name
    if color not in materials:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.diffuse_color = (*color, 1)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = mat.diffuse_color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = 0.31
        materials[color] = mat
    obj.data.materials.append(materials[color])
    if bevel:
        mod = obj.modifiers.new("Soft edge", "BEVEL")
        mod.width, mod.segments = bevel, 3
        mod.harden_normals = True
    return obj


def block(name, dims, color, pos=(0, 0, 0), bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    ob = bpy.context.object
    ob.scale = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(ob, name, color, bevel)


def drum(name, r, h, z, color, v=96, bevel=0.03):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=(0, 0, z))
    return finish(bpy.context.object, name, color, bevel)


def array(obj, extra=(), **settings):
    mod = attach(obj, extra)
    for key, value in dict(center=1, gizmos=False, **settings).items():
        write(mod, key, value)
    return mod


def animate(mod, key, start, peak):
    owner, prop = binding(mod, key)
    for f, v in ((1, start), (25, peak), (49, start)):
        write(mod, key, v)
        owner.keyframe_insert(data_path=prop, frame=f)


def path(name, coords, thickness, color, smooth=True):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 24
    data.bevel_depth = thickness
    data.bevel_resolution = 3
    sp = data.splines.new("BEZIER" if smooth else "POLY")
    pts = sp.bezier_points if smooth else sp.points
    pts.add(len(coords) - 1)
    for pt, co in zip(pts, coords):
        if smooth:
            pt.co = co
            pt.handle_left_type = pt.handle_right_type = "AUTO"
        else:
            pt.co = (*co, 1)
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    return finish(ob, name, color, 0)


gold = (0.94, 0.45, 0.115)
copper = (0.89, 0.19, 0.055)
teal = (0.012, 0.29, 0.32)
navy = (0.017, 0.041, 0.08)
ivory = (0.86, 0.76, 0.54)
silver = (0.38, 0.51, 0.63)
floor = (0.025, 0.034, 0.056)
target = (0, 0, 0)
camera, width = (5, -7, 15), 12

if kind == "rosette":
    # Faceted petals with a raised central ridge.
    def petal(name, color, x):
        mesh = bpy.data.meshes.new(name)
        vs = [
            (-0.63, 0, 0),
            (-0.16, -0.24, 0.03),
            (0.25, -0.19, 0.14),
            (0.63, 0, 0.32),
            (0.25, 0.19, 0.14),
            (-0.16, 0.24, 0.03),
            (0.06, 0, 0.32),
            (0, 0, -0.12),
        ]
        fs = [(i, (i + 1) % 6, 6) for i in range(6)] + [((i + 1) % 6, i, 7) for i in range(6)]
        mesh.from_pydata(vs, [], fs)
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        ob.location.x = x
        return finish(ob, name, color, 0.024)

    main = petal("Peacock • petals", teal, 0)
    b = petal("Saffron", gold, 10)
    c = petal("Vermilion", copper, 12)
    b.hide_render = c.hide_render = True
    m = array(
        main,
        [b, c],
        radius=0.75,
        count=9,
        rings=6,
        step=0.72,
        more=9,
        phase=0.19,
        growth=0.095,
        align=1,
        forward=0,
        stagger=True,
        rise=0.048,
    )
    animate(m, "phase", 0.00, 0.61)
    animate(m, "step", 0.48, 0.72)
    animate(m, "rings", 3, 6)
    drum("Jewel", 0.3, 0.42, 0.12, gold, 12)
    drum("Plinth", 4.92, 0.25, -0.32, navy)
    drum("Edge", 4.96, 0.06, -0.39, gold)
    camera, width = (0, -5, 17), 15.35
elif kind == "turbine":
    drum("Housing", 4.2, 0.5, -0.1, navy)
    drum("Trim", 4.08, 0.28, 0.11, silver)
    drum("Recess", 3.78, 0.32, 0.13, navy)
    main = block("Rotor • vanes", (2.55, 0.13, 0.66), silver, (0, 0, 0.68), 0.05)
    m = array(main, count=32, radius=2.39, align=5, rotation=(0.53, 0.0, 0.24))
    animate(m, "count", 12, 36)
    animate(m, "start", 0.0, 1.2)
    drum("Casing", 1.32, 0.74, 0.64, teal)
    drum("Brass collar", 1.12, 0.28, 1.0, gold)
    drum("Spindle", 0.89, 0.39, 1.1, navy, 12)
    drum("Inset", 0.63, 0.21, 1.25, silver)
    drum("Fastener", 0.34, 0.23, 1.35, teal, 6)
    array(drum("Studs", 0.083, 0.12, 0.28, gold, 6, 0.012), count=24, radius=3.94, align=5)
    width = 12.5
elif kind == "staircase":
    floor = (0.21, 0.27, 0.31)
    main = block("Floating oak • tread", (2.05, 0.48, 0.125), ivory, (0, 0, 0.18), 0.032)
    m = array(main, pattern=4, count=34, radius=1.23, turns=1.45, height=5.9, align=5)
    animate(m, "height", 3.2, 5.9)
    drum("Center column", 0.25, 6.4, 3.12, navy)
    drum("Cap", 0.29, 0.09, 6.36, gold)
    drum("Plinth", 2.65, 0.18, -0.02, teal)
    rails = array(
        drum("Balusters", 0.028, 1.02, 0.69, gold, 16, 0.01),
        pattern=4,
        count=34,
        radius=2.16,
        turns=1.45,
        height=5.9,
        align=5,
    )
    animate(rails, "height", 3.2, 5.9)
    rail = path(
        "Handrail",
        [
            (-2.16 * cos(t * 1.45 * tau), -2.16 * sin(t * 1.45 * tau), 5.9 * t)
            for t in (i / 256 for i in range(257))
        ],
        0.065,
        navy,
        False,
    )
    rail.location.z = 1.2
    for f, v in ((1, 3.2 / 5.9), (25, 1.0), (49, 3.2 / 5.9)):
        rail.scale.z = v
        rail.keyframe_insert(data_path="scale", frame=f)
    camera, target, width = (9, -13, 10), (0, 0, 3.1), 11.5
else:
    main = block("Porcelain • links", (0.95, 0.255, 0.95), teal, bevel=0.112)
    other = block("Amber • links", (0.76, 0.22, 0.76), gold, (10, 0, 0), 0.1)
    other.hide_render = True
    track = path(
        "Bend this path",
        [(-4, -1, 0), (-2, 1.55, 0.45), (0, 0, 1.25), (2, -1.55, 0.3), (4, 1, 0.1)],
        0.0,
        gold,
    )
    m = array(main, [other], pattern=5, path=track, align=4, count=36)
    animate(m, "count", 12, 36)
    animate(m, "twist", (0.0, 0.0, 0.0), (0.0, 0.26, 0.0))
    camera, target, width = (1, -9, 10), (0, 0, 0.45), 11.6

block("Stage", (200, 200, 0.1), floor, (0, 0, -0.62 if kind != "curve" else -1.1), 0.0)


def aim(o):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


bpy.ops.object.camera_add(location=camera)
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = width
aim(scene.camera)
for pos, energy, size, col in [
    ((-4, -5, 9), 1150, 6, (1, 0.86, 0.65)),
    ((5, 2, 7), 970, 5, (0.55, 0.82, 1)),
    ((-2, 6, 5), 820, 4, (1, 0.62, 0.37)),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    light = bpy.context.object
    light.data.energy, light.data.size, light.data.color = energy, size, col
    aim(light)
bpy.ops.object.select_all(action="DESELECT")
main.select_set(True)
bpy.context.view_layer.objects.active = main
scene.frame_set(25)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.region_3d.view_perspective = "CAMERA"
        area.spaces.active.overlay.show_overlays = False
        area.spaces.active.shading.color_type = "MATERIAL"
if "anim" in args:
    scene.render.filepath = str(root / ".cache" / kind / "frame_")
    scene.frame_step = 1
    bpy.ops.render.render(animation=True)
else:
    scene.render.filepath = "//" + kind + ".png"
    bpy.ops.wm.save_as_mainfile(filepath=str(root / "examples" / (kind + ".blend")), compress=True)
    scene.render.filepath = str(root / "images" / (kind + ".png"))
    bpy.ops.render.render(write_still=True)
