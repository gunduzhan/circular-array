"""Snapshot evaluated geometry. Never apply a modifier on the user's object."""

import bpy
from mathutils import Matrix
from .compat import current, write, read
from .parameters import SPECS


def inspect_geometry(context, host):
    """Measure evaluated geometry on demand without realizing the pattern."""
    graph = context.evaluated_depsgraph_get()
    unique = {}
    instances = triangles = mirrored = 0

    def account(obj, transform):
        nonlocal triangles, mirrored
        mesh = obj.data
        token = mesh.as_pointer()
        if token not in unique:
            unique[token] = (len(mesh.loop_triangles), len(mesh.uv_layers), len(mesh.materials))
        triangles += unique[token][0]
        mirrored += int(transform.determinant() < 0)

    evaluated = host.evaluated_get(graph)
    if evaluated.data.vertices:
        account(evaluated, evaluated.matrix_world)
    for item in graph.object_instances:
        if (
            item.is_instance
            and item.parent
            and item.parent.original == host
            and item.object.type == "MESH"
        ):
            account(item.object, item.matrix_world)
            instances += 1
    return dict(
        instances=instances,
        meshes=len(unique),
        triangles=triangles,
        mirrored=mirrored,
        missing_uv=sum(uv == 0 for _, uv, _ in unique.values()),
        slots=sum(n for _, _, n in unique.values()),
    )


def snapshot(context, host, mode, parent="NONE", hide=False):
    """Bake one frame to a new collection. Roll back only data made here."""
    mod = current(host)
    if mod != host.modifiers[-1]:
        raise ValueError("Move Circular Array to the bottom of the modifier stack before baking")
    if not mod.show_viewport:
        raise ValueError("Enable the modifier in the viewport")
    if read(mod, "pattern") == 5:
        path = read(mod, "path")
        if not path or path.type != "CURVE" or not path.data.splines:
            raise ValueError("Choose a valid curve before baking")
    if read(mod, "center") == 4 and read(mod, "pattern") != 5 and not read(mod, "pivot"):
        raise ValueError("Choose a center object before baking")
    for index in range(1, read(mod, "slots")):
        source = read(mod, f"source{index}")
        if not source or source == host or source.type != "MESH":
            raise ValueError(f"Choose a valid mesh for source {index + 1}")
    clone = host.copy()
    result = bpy.data.collections.new(host.name + " • Baked")
    created, meshes, shared = [], [], {}
    try:
        context.scene.collection.children.link(result)
        result.objects.link(clone)
        clone.animation_data_clear()
        # Preserve animated input values at the current frame.
        evaluated = host.evaluated_get(context.evaluated_depsgraph_get())
        live, temp = current(evaluated), current(clone)
        for k, (_, kind, *_) in SPECS.items():
            if kind != "Object":
                write(temp, k, read(live, k))
        write(temp, "realize", mode == "MESH")
        write(temp, "gizmos", False)
        dg = context.evaluated_depsgraph_get()
        records = []

        def record(obj, matrix):
            key = obj.data.as_pointer()
            if key not in shared:
                mesh = obj.data.copy()
                meshes.append(mesh)
                shared[key] = mesh
                if not mesh.vertices:
                    raise ValueError("No mesh geometry at this frame")
            if len(records) >= 10000:
                raise ValueError("Over 10,000 separate objects. Reduce Count or use Bake to Mesh")
            records.append((shared[key], matrix.copy()))

        if mode == "MESH":
            obj = clone.evaluated_get(dg)
            record(obj, obj.matrix_world)
        else:
            for item in dg.object_instances:
                if (
                    item.is_instance
                    and item.parent
                    and item.parent.original == clone
                    and item.object.type == "MESH"
                ):
                    record(item.object, item.matrix_world)
        if not records:
            raise ValueError("No mesh instances found. Check the path, sources and skip probability")
        root = None
        if parent == "EMPTY":
            root = bpy.data.objects.new(host.name + " • Pivot", None)
            created.append(root)
            result.objects.link(root)
            root.matrix_world = host.matrix_world
        elif parent == "SOURCE":
            root = host
        used = set()
        for i, (mesh, world) in enumerate(records):
            if mode == "OBJECTS" and mesh in used:
                mesh = mesh.copy()
                meshes.append(mesh)
            used.add(mesh)
            obj = bpy.data.objects.new(f"{host.name}_CA_{i + 1:04d}", mesh)
            created.append(obj)
            result.objects.link(obj)
            if root:
                obj.parent = root
                obj.matrix_parent_inverse = root.matrix_world.inverted_safe()
            # Unparented Blender objects cannot represent shear with ordinary TRS.
            local = Matrix.LocRotScale(*world.decompose())
            error = max(abs(a - b) for row, other in zip(world, local) for a, b in zip(row, other))
            if error > 0.0001:
                if mode == "LINKED":
                    raise ValueError("Sheared transform. Use Bake to Objects or Mesh")
                mesh.transform(local.inverted_safe() @ world)
            obj.matrix_world = local
        if hide:
            host.hide_set(True)
            host.hide_render = True
        return result
    except Exception:
        for ob in reversed(created):
            bpy.data.objects.remove(ob, do_unlink=True)
        for mesh in meshes:
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
        bpy.data.collections.remove(result)
        raise
    finally:
        bpy.data.objects.remove(clone, do_unlink=True)
