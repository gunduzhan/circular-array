"""Construct a versioned native modifier and maintain its viewport controls."""

import bpy
from .compat import SCHEMA, write
from .graph import Graph
from .distribution import frame, distribution, X, Z


def move_only(node):
    # Center Offset is a translation. The two angle dials have separate inputs.
    node.use_rotation_x = node.use_rotation_y = node.use_rotation_z = False
    node.use_scale_x = node.use_scale_y = node.use_scale_z = False


@bpy.app.handlers.persistent
def update_center_gizmos(_file=None):
    """Patch only the original offset-only wiring in local 2.0.0 groups."""
    for tree in bpy.data.node_groups:
        if (
            tree.library
            or not tree.is_editable
            or tree.get("ca_schema") != SCHEMA
            or tree.get("ca_move_only")
        ):
            continue
        handles = [n for n in tree.nodes if n.bl_idname == "GeometryNodeGizmoTransform"]
        if len(handles) != 1:
            continue
        handle = handles[0]
        if not handle.inputs["Value"].is_linked or handle.inputs["Rotation"].is_linked:
            continue
        combine = handle.inputs["Value"].links[0].from_node
        if combine.bl_idname != "FunctionNodeCombineTransform":
            continue
        if combine.inputs["Rotation"].is_linked or combine.inputs["Scale"].is_linked:
            continue
        links = combine.inputs["Translation"].links
        if not links or links[0].from_node.bl_idname != "NodeGroupInput":
            continue
        if links[0].from_socket.identifier != tree.get("ca_inputs", {}).get("offset"):
            continue
        if all(
            getattr(handle, f"use_{kind}_{axis}")
            for kind in ("translation", "rotation", "scale")
            for axis in "xyz"
        ):
            move_only(handle)
            tree["ca_move_only"] = True


def sources(g, base, rand):
    host, basis, inv, *_ = base
    p = g.p
    items = [g.transform(g.geometry, scale=host["Scale"])]
    group = [items[0]]
    weights = [p["weight0"]]
    for i in range(1, 8):
        info = g.node("GeometryNodeObjectInfo", p[f"source{i}"]).outputs
        used = g.lt(i, p["slots"])
        weights.append(g.choose(used, p[f"weight{i}"], 0))
        rot = g.compose(info["Rotation"], g.inverse(host["Rotation"]))
        obj = g.transform(info["Geometry"], rot=rot, scale=info["Scale"])
        items.append(g.choose(used, obj, None, "GEOMETRY"))
        relative = g.rotate(g.minus(info["Location"], host["Location"]), g.inverse(host["Rotation"]))
        group.append(g.transform(items[-1], offset=relative))
    mode = p["source_mode"]
    total = weights[0]
    sums = [total]
    for w in weights[1:]:
        total = g.add(total, w)
        sums.append(total)
    chance = rand(8)
    target = g.mul(total, chance)
    # Choose the first cumulative weight greater than the draw.
    weighted = 7
    for i in reversed(range(7)):
        weighted = g.choose(g.lt(target, sums[i]), i, weighted)
    index = g.out("GeometryNodeInputIndex")
    pick = g.pick(
        mode,
        [
            g.mod(index, p["slots"]),
            g.mod(index, g.minimum(p["slots"], 2)),
            g.floor(g.mul(p["slots"], chance)),
            g.choose(total, weighted, 0),
            0,
        ],
    )
    collection = g.choose(
        g.eq(mode, 4), g.combine([g.combine(group)], True), g.combine(items, True), "GEOMETRY"
    )
    return collection, pick


def gizmos(g, base):
    p = g.p
    _, _, _, plane, center, _, r, _ = base
    up, right = g.rotate(Z, plane), g.rotate(X, plane)
    handle = g.node(
        "GeometryNodeGizmoTransform", g.out("FunctionNodeCombineTransform", p["offset"]), center
    )
    move_only(handle)
    parts = [
        g.choose(
            p["anchor"], None, g.out("GeometryNodeGizmoLinear", p["radius"], center, right), "GEOMETRY"
        ),
        g.out("GeometryNodeGizmoDial", p["start"], center, up, False, r),
        g.out("GeometryNodeGizmoLinear", p["height"], center, up),
        handle.outputs[0],
    ]
    dial = g.out("GeometryNodeGizmoDial", p["sweep"], center, up, False, g.mul(0.8, r))
    parts.append(g.choose(g.eq(p["pattern"], 1), dial, None, "GEOMETRY"))
    return g.choose(g.mul(p["gizmos"], g.lt(p["pattern"], 5)), g.combine(parts), None, "GEOMETRY")


def populate(g):
    p = g.p
    index = g.out("GeometryNodeInputIndex")

    def rand(channel, vector=False):
        return g.out(
            "FunctionNodeRandomValue",
            0,
            1,
            index,
            g.add(p["seed"], 997 * channel),
            data_type="FLOAT_VECTOR" if vector else "FLOAT",
        )

    def jitter(key, channel, vector=False):
        amplitude = g.mul(p["random"], p[key])
        if vector:
            return g.scale(g.minus(rand(channel, True), 0.5), g.mul(2, amplitude))
        return g.mul(g.sub(g.mul(2, rand(channel)), 1), amplitude)

    base = frame(g)
    host, basis, inv, *_ = base
    points, aim, ring, valid, i = distribution(g, base, jitter)
    pool, pick = sources(g, base, rand)
    scale = g.maximum(0.001, g.add(p["scale"], g.mul(ring, p["growth"])))
    variation = g.choose(
        p["uniform"], jitter("scale_jitter", 4), jitter("scale_jitter", 5, True), "VECTOR"
    )
    scale = g.scale(g.plus(variation, 1), scale)
    rot = g.euler(
        g.plus(g.plus(p["rotation"], g.scale(p["twist"], i)), jitter("rotation_jitter", 6, True))
    )
    rot = g.compose(g.compose(host["Rotation"], inv), rot)
    rot = g.compose(rot, aim)
    keep = g.sub(1, g.lt(rand(7), g.mul(p["random"], p["skip"])))
    placed = g.out("GeometryNodeInstanceOnPoints", points, keep, pool, True, pick, rot, scale)
    geo = g.choose(p["realize"], g.out("GeometryNodeRealizeInstances", placed), placed, "GEOMETRY")
    geo = g.combine([geo, gizmos(g, base)])
    geo = g.transform(geo, rot=g.compose(basis, g.inverse(host["Rotation"])))
    geo = g.transform(geo, scale=g.vec("DIVIDE", 1, host["Scale"]))
    g.finish(g.choose(valid, geo, g.geometry, "GEOMETRY"))


def build():
    tree = bpy.data.node_groups.new("Circular Array • 2.0", "GeometryNodeTree")
    try:
        populate(Graph(tree))
        tree["ca_schema"] = SCHEMA
        tree["ca_move_only"] = True
        return tree
    except Exception:
        bpy.data.node_groups.remove(tree)
        raise


def attach(obj, extra=()):
    tree = (
        next(
            (t for t in bpy.data.node_groups if t.get("ca_schema") == SCHEMA and t.library is None), None
        )
        or build()
    )
    mod = obj.modifiers.new("Circular Array", "NODES")
    try:
        mod.node_group = tree
        mod.show_expanded = False
        for i, source in enumerate(extra[:7], 1):
            write(mod, f"source{i}", source)
        write(mod, "slots", min(8, 1 + len(extra)))
        return mod
    except Exception:
        obj.modifiers.remove(mod)
        raise
