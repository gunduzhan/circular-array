"""Run with blender -b --factory-startup --python-exit-code 1 -P tests/integration.py."""

import bpy
from pathlib import Path
from math import pi
from mathutils import Vector
import sys
import tempfile
import importlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
if "--" in sys.argv:
    ca = importlib.import_module(sys.argv[sys.argv.index("--") + 1])
else:
    import circular_array as ca

    ca.register()
    ca.unregister()
    ca.register()

kit = ca.operators
read, write = kit.read, kit.write
ctx = bpy.context
host = ctx.object
child = bpy.data.objects.new("Unrelated", None)
ctx.collection.objects.link(child)
child.parent = host
child.location = (10, 20, 30)
assert bpy.ops.object.circular_array() == {"FINISHED"}
mod = kit.current(host)
assert all(link.is_valid for link in mod.node_group.links)
assert len(bpy.data.node_groups) == 1
original = host.matrix_world.copy()


def check_center(tree):
    handles = [n for n in tree.nodes if n.bl_idname == "GeometryNodeGizmoTransform"]
    assert len(handles) == 1
    handle = handles[0]
    for axis in "xyz":
        assert getattr(handle, f"use_translation_{axis}")
        assert not getattr(handle, f"use_rotation_{axis}")
        assert not getattr(handle, f"use_scale_{axis}")
    for kind, keys in (("Dial", ("start", "sweep")), ("Linear", ("radius", "height"))):
        ids = {
            n.inputs["Value"].links[0].from_socket.identifier
            for n in tree.nodes
            if n.bl_idname == "GeometryNodeGizmo" + kind
        }
        assert ids == {tree["ca_inputs"][key] for key in keys}
    return handle


handle = check_center(mod.node_group)
# Reproduce the 2.0.0 defaults, preserving any custom axis selection.
del mod.node_group["ca_move_only"]
for axis in "xyz":
    setattr(handle, f"use_rotation_{axis}", True)
    setattr(handle, f"use_scale_{axis}", True)
handle.use_scale_z = False
ca.update_center_gizmos()
assert handle.use_rotation_x and not handle.use_scale_z
handle.use_scale_z = True
ca.update_center_gizmos()
check_center(mod.node_group)


def set_values(**values):
    for key, v in values.items():
        write(mod, key, v)
    ctx.view_layer.update()


def instances(**values):
    set_values(**values)
    dg = ctx.evaluated_depsgraph_get()
    return [
        (item.matrix_world.copy(), len(item.object.data.vertices))
        for item in dg.object_instances
        if item.is_instance
        and item.parent
        and item.parent.original == host
        and item.object.type == "MESH"
    ]


def near(value, target):
    assert (Vector(value) - Vector(target)).length < 0.0002, (value, target)


def pos(**values):
    return [mat.translation for mat, _ in instances(**values)]


assert len(pos()) == 6
for n in (1, 2, 6, 360, 10000):
    arr = pos(count=n)
    assert len(arr) == n
    near(arr[0], (0, 0, 0))
near(pos(count=4, start=pi / 2)[0], (2, -2, 0))
near(pos(pattern=1, sweep=pi, count=3, start=0.0)[-1], (4, 0, 0))
near(pos(pattern=2, count=4)[1], (2, -1, 0))
near(pos(pattern=3, count=9, turns=2.0, end=5.0)[4], (-1.5, 0, 0))
near(pos(pattern=4, height=3.0, turns=2.0)[-1], (0, 0, 3))
near(pos(height_mode=1)[-1], (0, 0, 6))
kit.presets.apply(mod, {})
assert len(pos(rings=3, more=6)) == 36
assert len(pos(rings=1, method=1, distance=pi / 2)) == 8
assert len(pos(method=2)) >= 1
kit.presets.apply(mod, {})
host.location = (5, 2, 1)
host.scale = (-2, 3, 1)
host.rotation_euler.z = pi / 2
near(pos(count=4, center=3, space=1, anchor=True, align=5)[0], host.location)
near(pos()[1], (-2, 5, 1))
host.matrix_world = original
kit.presets.apply(mod, {})
a = pos(random=True, position_jitter=0.3, scale_jitter=0.4)
assert a == pos() and a != pos(seed=115)
assert pos(skip=1.0) == []
before = (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections))
try:
    kit.snapshot(ctx, host, "LINKED")
    raise AssertionError("An empty pattern was baked")
except ValueError:
    pass
assert before == (len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections))
kit.presets.apply(mod, {})
for name, values in kit.presets.BUILTINS.items():
    kit.presets.apply(mod, values)
    assert len(pos()) > 0, name
assert len(kit.presets.BUILTINS) == 16
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "demo.json"
    kit.presets.save_file(path, kit.presets.snapshot(mod))
    assert kit.presets.load_file(path) == kit.presets.snapshot(mod)
    old = path.with_suffix(".py")
    old.write_text("import bpy\nprops = bpy.context.scene.circular_array_props\nprops.count = 9")
    assert kit.presets.load_file(old)["count"] == 9
    old.write_text("props.count = print('never execute')")
    try:
        kit.presets.load_file(old)
        raise AssertionError("unsafe preset")
    except ValueError:
        pass
kit.presets.apply(mod, {})
curve = bpy.data.curves.new("Test Path", "CURVE")
curve.dimensions = "3D"
path = bpy.data.objects.new("Path", curve)
ctx.collection.objects.link(path)
for x, y in ((0, 1), (1, 4)):
    sp = curve.splines.new("POLY")
    sp.points.add(1)
    sp.points[0].co = (x, 0, 0, 1)
    sp.points[1].co = (y, 0, 0, 1)
path.scale.x = 2
arr = pos(pattern=5, path=path, count=5, align=4)
assert len(arr) == 5
for i, p in enumerate(arr):
    near(p, (i * 2, 0, 0))
near(pos(offset_unit=1, travel=1.0)[0], (1, 0, 0))
for kind in ("NURBS", "BEZIER"):
    curve.splines.clear()
    sp = curve.splines.new(kind)
    pts = sp.bezier_points if kind == "BEZIER" else sp.points
    pts.add(3)
    for i, pt in enumerate(pts):
        if kind == "BEZIER":
            pt.co = (i, 1, 0)
            pt.handle_left_type = pt.handle_right_type = "AUTO"
        else:
            pt.co = (i, 1, 0, 1)
    assert len(pos()) == 5
bpy.data.objects.remove(path, do_unlink=True)
assert not pos()
kit.presets.apply(mod, {})
bpy.ops.mesh.primitive_plane_add(location=(3, 0, 0))
other = ctx.object
ctx.view_layer.objects.active = host
assert [v for _, v in instances(slots=2, source1=other, count=4)] == [8, 4, 8, 4]
assert [v for _, v in instances(source_mode=3, weight0=0.0)] == [4] * 4
assert [v for _, v in instances(source_mode=4)] == [12] * 4
set_values(source_mode=0)
stats = kit.inspect_geometry(ctx, host)
assert stats["triangles"] == 28 and stats["meshes"] == 2 and stats["missing_uv"] == 0, stats
for mode, expected in (("LINKED", 2), ("OBJECTS", 4), ("MESH", 1)):
    coll = kit.snapshot(ctx, host, mode)
    assert len({o.data for o in coll.objects}) == expected
    assert sum(len(o.data.vertices) for o in coll.objects) == 24
    assert all(o.data.uv_layers for o in coll.objects)
assert host.matrix_world == original
assert child.parent == host and child.location[:] == (10, 20, 30)
assert bpy.ops.circular_array.edit(action="DUPLICATE") == {"FINISHED"}
dup = ctx.object
write(kit.current(dup), "count", 3)
assert read(mod, "count") == 4
assert bpy.ops.circular_array.edit(action="REMOVE") == {"FINISHED"}
assert not kit.current(dup)
assert kit.current(host)
assert len(bpy.data.node_groups) == 1
set_values(realize=True)
assert len(host.evaluated_get(ctx.evaluated_depsgraph_get()).data.vertices) == 24
if "--" in sys.argv:
    import addon_utils

    addon_utils.disable(ca.__name__, default_set=True)
else:
    ca.unregister()
assert ca.update_center_gizmos not in bpy.app.handlers.load_post
assert not bpy.app.timers.is_registered(ca.update_center_gizmos)
with tempfile.TemporaryDirectory() as folder:
    filepath = str(Path(folder) / "roundtrip.blend")
    bpy.ops.wm.save_as_mainfile(filepath=filepath)
    bpy.ops.wm.open_mainfile(filepath=filepath)
    src = bpy.data.objects["Cube"]
    check_center(kit.current(src).node_group)
    assert len(src.evaluated_get(ctx.evaluated_depsgraph_get()).data.vertices) == 24
    assert bpy.data.objects["Unrelated"].parent == src
print("PASS Circular Array", bpy.app.version_string)
