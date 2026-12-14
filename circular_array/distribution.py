"""Parametric paths. Evaluate ring fields before duplicating each ring's vertex."""

from math import pi, tau, sqrt

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def frame(g):
    p = g.p
    host = g.node("GeometryNodeObjectInfo", g.out("GeometryNodeSelfObject")).outputs
    world = p["space"]
    basis = g.choose(world, g.euler((0, 0, 0)), host["Rotation"], "ROTATION")
    inv = g.inverse(basis)

    def relative(loc):
        return g.rotate(g.minus(loc, host["Location"]), inv)

    plane = g.pick(p["axis"], [g.xyz(0, pi / 2, 0), g.xyz(-pi / 2, 0, 0), g.xyz(0, 0, 0)], "VECTOR")
    plane = g.euler(plane)
    r = g.mul(p["radius"], g.choose(p["diameter"], 0.5, 1))
    pivot = g.node("GeometryNodeObjectInfo", p["pivot"]).outputs["Location"]
    origin = g.pick(
        p["center"],
        [g.rotate(g.xyz(r, 0, 0), plane), 0, 0, relative((0, 0, 0)), relative(pivot), 0],
        "VECTOR",
    )
    center = g.plus(origin, p["offset"])
    anchor = g.mul(p["anchor"], g.mul(g.lt(0, p["center"]), g.lt(p["pattern"], 2)))
    flat = g.node("ShaderNodeSeparateXYZ", g.rotate(center, g.inverse(plane))).outputs
    r = g.choose(anchor, g.vec("LENGTH", g.xyz(flat[0], flat[1], 0)), r)
    angle0 = g.choose(anchor, g.math("ARCTAN2", flat[1], flat[0]), 0)
    center = g.choose(anchor, g.rotate(g.xyz(flat[0], flat[1], 0), plane), center, "VECTOR")
    path = g.node("GeometryNodeObjectInfo", p["path"]).outputs
    curve = g.transform(
        path["Geometry"], relative(path["Location"]), g.compose(path["Rotation"], inv), path["Scale"]
    )
    return host, basis, inv, plane, center, curve, r, angle0


def points(g, radius, length, scale):
    p = g.p
    box = g.node("GeometryNodeBoundBox", g.geometry).outputs
    size = g.mul(p["scale"], g.vec("LENGTH", g.vec("MULTIPLY", scale, g.minus(box["Max"], box["Min"]))))
    spacing = g.choose(g.eq(p["method"], 2), g.add(size, p["gap"]), p["distance"])
    mode = p["pattern"]
    loop = g.pick(mode, [1, g.eq(p["sweep"], tau), 1, 0, 0, p["closed"]])
    # Ramanujan approximation for ellipse circumference.
    a, b = radius, p["ry"]
    ellipse = g.mul(
        pi,
        g.sub(g.mul(3, g.add(a, b)), g.math("SQRT", g.mul(g.add(g.mul(3, a), b), g.add(a, g.mul(3, b))))),
    )
    run = g.pick(
        mode,
        [
            g.mul(tau, a),
            g.mul(p["sweep"], a),
            ellipse,
            g.mul(pi, g.mul(g.add(a, p["end"]), p["turns"])),
            g.mul(tau, g.mul(a, p["turns"])),
            length,
        ],
    )
    count = g.choose(
        p["method"], g.add(g.floor(g.div(run, g.maximum(0.00001, spacing))), g.sub(1, loop)), p["count"]
    )
    layers = g.choose(g.eq(mode, 5), 1, p["rings"])
    line = g.out("GeometryNodeMeshLine", layers)
    ring_id = g.out("GeometryNodeInputIndex")
    line = g.out(
        "GeometryNodeStoreNamedAttribute",
        line,
        True,
        ".ca_ring",
        ring_id,
        data_type="INT",
        domain="POINT",
    )
    ring = g.out("GeometryNodeInputNamedAttribute", ".ca_ring", data_type="INT")
    n = g.maximum(1, g.minimum(g.add(count, g.mul(ring, p["more"])), g.floor(g.div(100000, layers))))
    dup = g.node("GeometryNodeDuplicateElements", line, True, n, domain="POINT")
    i = dup.outputs["Duplicate Index"]
    t = g.div(i, g.maximum(1, g.sub(n, g.sub(1, loop))))
    return dup.outputs[0], i, ring, n, t


def distribution(g, base, jitter):
    host, basis, inv, plane, center, curve, r, angle0 = base
    p, mode = g.p, g.p["pattern"]
    length = g.out("GeometryNodeCurveLength", curve)
    pts, i, ring, n, t = points(g, r, length, host["Scale"])
    spiral, path = g.eq(mode, 3), g.eq(mode, 5)
    golden = g.mul(spiral, p["golden"])
    phase = g.add(g.mul(ring, p["phase"]), g.mul(g.mul(p["stagger"], g.mod(ring, 2)), g.div(pi, n)))
    sweep = g.pick(mode, [tau, p["sweep"], tau, g.mul(tau, p["turns"]), g.mul(tau, p["turns"])])
    sign = g.choose(p["clockwise"], -1, 1)
    delta = g.choose(golden, g.mul(i, pi * (3 - sqrt(5))), g.mul(t, sweep))
    angle = g.add(
        g.add(g.add(pi, angle0), p["start"]),
        g.add(phase, g.add(g.mul(sign, delta), jitter("angle_jitter", 1))),
    )
    radial = g.mul(g.sub(p["end"], r), g.choose(golden, g.math("SQRT", t), t))
    pad = g.add(g.mul(ring, p["step"]), jitter("radius_jitter", 2))
    a = g.add(g.add(r, pad), g.mul(spiral, radial))
    b = g.choose(g.eq(mode, 2), g.add(p["ry"], pad), a)
    c, s = g.math("COSINE", angle), g.math("SINE", angle)
    slope = g.pick(p["height_mode"], [t, g.mul(t, p["turns"]), i, 1])
    z = g.add(g.mul(ring, p["rise"]), g.mul(slope, p["height"]))
    tilt = g.euler(g.xyz(0, 0, g.choose(g.eq(mode, 2), p["ellipse"], 0)))
    orient = g.compose(tilt, plane)
    xy = g.xyz(g.mul(a, c), g.mul(b, s), 0)
    pos = g.plus(center, g.rotate(g.xyz(g.mul(a, c), g.mul(b, s), z), orient))
    radial_dir = g.rotate(xy, orient)
    dr = g.mul(spiral, g.sub(p["end"], r))
    speed = g.mul(sign, sweep)
    dx = g.sub(g.mul(dr, c), g.mul(speed, g.mul(a, s)))
    dy = g.add(g.mul(dr, s), g.mul(speed, g.mul(b, c)))
    dz = g.mul(p["height"], g.pick(p["height_mode"], [1, p["turns"], g.sub(n, 1), 0]))
    tangent = g.rotate(g.xyz(dx, dy, 0), orient)
    inclined = g.rotate(g.xyz(dx, dy, dz), orient)
    up = g.rotate(Z, plane)

    offset = g.choose(p["offset_unit"], g.div(p["travel"], length), p["factor"])
    # Open paths trim the available interval instead of piling up copies at an end.
    fraction = g.choose(p["clockwise"], g.sub(1, t), t)
    trim = g.minimum(1, g.math("ABSOLUTE", offset))
    opened = g.add(g.minimum(1, g.maximum(0, offset)), g.mul(g.sub(1, trim), fraction))
    factor = g.choose(p["closed"], g.mod(g.add(fraction, offset), 1), opened)
    sample = g.node("GeometryNodeSampleCurve", curve, None, factor, use_all_curves=True).outputs
    pos = g.choose(path, sample["Position"], pos, "VECTOR")
    forward = g.pick(p["align"], [Y, radial_dir, g.scale(radial_dir, -1), tangent, inclined], "VECTOR")
    forward = g.choose(path, g.scale(sample["Tangent"], sign), forward, "VECTOR")
    up = g.choose(path, sample["Normal"], up, "VECTOR")
    axes = [X, Y, Z]
    local_f = g.pick(p["forward"], axes + [(-1, 0, 0), (0, -1, 0), (0, 0, -1)], "VECTOR")
    local_up = g.pick(p["up"], axes, "VECTOR")

    def axes_rot(f, u):
        return g.out("FunctionNodeAxesToRotation", f, u, primary_axis="Y", secondary_axis="Z")

    aim = g.compose(g.inverse(axes_rot(local_f, local_up)), axes_rot(forward, up))
    rot = g.choose(p["align"], aim, g.euler((0, 0, 0)), "ROTATION")
    orbit = g.compose(
        g.compose(g.inverse(plane), g.euler(g.xyz(0, 0, g.sub(angle, g.add(pi, angle0))))), plane
    )
    rot = g.choose(g.eq(p["align"], 5), orbit, rot, "ROTATION")
    pos = g.plus(pos, jitter("position_jitter", 3, True))
    pts = g.out("GeometryNodeSetPosition", pts, True, pos)
    valid = g.choose(path, g.lt(0.000001, length), 1)
    return pts, rot, ring, valid, i
