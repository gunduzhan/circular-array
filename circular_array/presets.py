"""Data-only presets and a restricted, non-executing v1 reader."""

import ast
import json
import math
from pathlib import Path
from .parameters import SPECS, CHOICES, DEFAULTS, PATTERN_KEYS
from .compat import read, write

BUILTINS = {
    "Basic Circle": {},
    "Half Circle": dict(pattern=1, count=9, sweep=math.pi),
    "Ellipse": dict(pattern=2, count=16, radius=3.0, ry=1.6, align=3),
    "Basic Spiral": dict(pattern=3, count=36, radius=0.3, end=4.0, turns=2.5),
    "Bolt Pattern": dict(count=8, radius=2.25, align=5),
    "Wheel Spokes": dict(count=12, radius=1.5, align=1, forward=0),
    "Clock Face": dict(count=60, radius=3.0, align=2),
    "Turbine": dict(count=32, radius=2.4, align=5, rotation=(0.53, 0.0, 0.24)),
    "Spiral Staircase": dict(pattern=4, count=34, turns=1.45, radius=1.23, height=5.9, align=5),
    "Columns": dict(count=12, radius=5.0, align=2),
    "Chandelier": dict(count=8, rings=3, step=0.75, more=4, rise=0.65, stagger=True),
    "Tiered Seating": dict(pattern=1, count=10, sweep=math.pi, rings=5, more=3, rise=0.45, align=2),
    "Flower": dict(
        count=9,
        radius=0.75,
        rings=6,
        step=0.72,
        more=9,
        phase=0.61,
        growth=0.095,
        align=1,
        forward=0,
        stagger=True,
        rise=0.048,
    ),
    "Sunburst": dict(count=48, radius=3.0, align=1, random=True, scale_jitter=0.35),
    "Phyllotaxis": dict(pattern=3, count=233, radius=0.0, end=5.0, golden=True, scale=0.2),
    "Random Orbit": dict(
        count=40,
        radius=4.0,
        random=True,
        scale_jitter=0.25,
        radius_jitter=0.6,
        rotation_jitter=0.3,
        skip=0.08,
    ),
}


def snapshot(mod):
    data = {}
    for k in sorted(PATTERN_KEYS):
        v = read(mod, k)
        data[k] = list(v) if SPECS[k][1] in ("Euler", "Vector") else v
    return data


def validate(data):
    if not isinstance(data, dict) or data.keys() - PATTERN_KEYS:
        raise ValueError("Unknown preset parameters")

    def finite(n):
        return type(n) in (int, float) and math.isfinite(n) and abs(n) <= 1e8

    for k, v in data.items():
        label, kind, _, *limits = SPECS[k]
        if kind in ("Euler", "Vector"):
            ok = isinstance(v, (tuple, list)) and len(v) == 3 and all(map(finite, v))
        elif kind == "Bool":
            ok = type(v) is bool
        else:
            ok = finite(v) and (kind != "Int" or type(v) is int)
            if limits:
                ok = ok and limits[0] <= v <= limits[1]
            if k in CHOICES:
                ok = ok and 0 <= v < len(CHOICES[k])
        if not ok:
            raise ValueError("Invalid preset value for " + label)
    return data


def apply(mod, data):
    validate(data)
    old = snapshot(mod)
    try:
        for k in PATTERN_KEYS:
            write(mod, k, data.get(k, DEFAULTS[k]))
    except Exception:
        for k, v in old.items():
            write(mod, k, v)
        raise


def legacy(props):
    def get(key, fallback):
        return props.get(key, fallback)

    def mode(key, choices):
        value = get(key, 0)
        return choices.index(value) if isinstance(value, str) else int(value)

    pattern = (0, 2, 5)[mode("distribution_mode", ["CIRCULAR", "ELLIPTICAL", "CURVE"])]
    height = mode("vertical_mode", ["SINGLE", "INCREMENTAL", "SPIRAL"])
    if height == 2 and pattern == 0:
        pattern = 4
    direction = -1 if get("spiral_direction", 0) in (1, "DOWN") else 1
    r = get("radius", 2.0)

    def scalar(key):
        v = get(key, 0.0)
        return v[0] if isinstance(v, (tuple, list)) else v

    return validate(
        dict(
            pattern=pattern,
            count=get("count", 6),
            radius=r,
            ry=r * get("ellipse_ratio", 0.5),
            start=get("rotation_offset", 0.0),
            ellipse=get("ellipse_rotation", 0.0),
            height_mode=(3, 2, 1)[height],
            height=direction * get("vertical_offset", 0.0),
            turns=get("spiral_revolutions", 1.0),
            random=bool(get("use_random", False)),
            seed=get("random_seed", 1),
            scale_jitter=min(0.999, scalar("random_scale")),
            rotation_jitter=math.radians(scalar("random_rotation")),
            position_jitter=scalar("random_offset"),
            align=4 if pattern == 5 and get("follow_curve_rotation", True) else 0,
            offset_unit=mode("curve_offset_units", ["FACTOR", "DISTANCE"]),
            factor=get("curve_offset", 0.0),
            travel=get("curve_offset_distance", 0.0),
        )
    )


def load_file(path):
    path = Path(path)
    if path.stat().st_size > 65536:
        raise ValueError("Preset exceeds 64 KiB")
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".py":
        data = {}
        for node in ast.parse(text).body:
            if isinstance(node, ast.Import) and [a.name for a in node.names] == ["bpy"]:
                continue
            if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                raise ValueError("Only v1 preset assignments are supported")
            target = ast.unparse(node.targets[0])
            if target == "props" and ast.unparse(node.value) == "bpy.context.scene.circular_array_props":
                continue
            if not target.startswith("props."):
                raise ValueError("Unsupported assignment")
            data[target[6:]] = ast.literal_eval(node.value)
        if not data:
            raise ValueError("Empty v1 preset")
        return legacy(data)
    doc = json.loads(text)
    if not isinstance(doc, dict) or doc.get("version") != 2:
        raise ValueError("Expected a Circular Array v2 preset")
    return validate(doc.get("values"))


def save_file(path, values):
    path = Path(path)
    content = json.dumps(dict(version=2, values=validate(values)), indent=2)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(content, encoding="utf8")
    temp.replace(path)
