"""Small helpers for constructing a self-contained, editable Geometry Nodes tree."""

from collections import defaultdict
import bpy
from .parameters import SPECS, CHOICES


class Graph:
    def __init__(self, tree):
        self.tree = tree
        tree.is_modifier = True
        tree.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        tree.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ids = {}
        for key, (label, kind, value, *limits) in SPECS.items():
            base = {"Angle": "Float", "Distance": "Float", "Euler": "Vector"}.get(kind, kind)
            s = tree.interface.new_socket(name=label, in_out="INPUT", socket_type="NodeSocket" + base)
            if kind in ("Angle", "Distance", "Euler"):
                s.subtype = kind.upper()
            if hasattr(s, "force_non_field"):
                s.force_non_field = True
            if key in CHOICES:
                limits = [0, len(CHOICES[key]) - 1]
                s.description = ", ".join(f"{i} = {name}" for i, name in enumerate(CHOICES[key]))
            if limits:
                s.min_value, s.max_value = limits
            if value is not None:
                s.default_value = value
            ids[key] = s.identifier
        tree["ca_inputs"] = ids
        inputs = self.node("NodeGroupInput")
        self.p = {k: inputs.outputs[SPECS[k][0]] for k in ids}
        self.geometry = inputs.outputs[0]

    def connect(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        elif value is not None:
            if socket.type == "VECTOR" and isinstance(value, (float, int)):
                value = (value,) * 3
            socket.default_value = value

    def node(self, name, *args, **settings):
        n = self.tree.nodes.new(name)
        for key, value in settings.items():
            setattr(n, key, value)
        sockets = [s for s in n.inputs if s.enabled and s.type != "MENU"]
        for s, value in zip(sockets, args):
            self.connect(s, value)
        return n

    def out(self, name, *args, **kw):
        return next(s for s in self.node(name, *args, **kw).outputs if s.enabled)

    def math(self, op, *args):
        return self.out("ShaderNodeMath", *args, operation=op)

    def add(self, a, b):
        return self.math("ADD", a, b)

    def sub(self, a, b):
        return self.math("SUBTRACT", a, b)

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def div(self, a, b):
        return self.math("DIVIDE", a, b)

    def eq(self, a, b):
        return self.math("COMPARE", a, b, 0.001)

    def lt(self, a, b):
        return self.math("LESS_THAN", a, b)

    def mod(self, a, b):
        return self.math("FLOORED_MODULO", a, b)

    def floor(self, a):
        return self.math("FLOOR", a)

    def maximum(self, a, b):
        return self.math("MAXIMUM", a, b)

    def minimum(self, a, b):
        return self.math("MINIMUM", a, b)

    def xyz(self, x, y, z):
        return self.out("ShaderNodeCombineXYZ", x, y, z)

    def vec(self, op, a, *args):
        return self.out("ShaderNodeVectorMath", a, *args, operation=op)

    def plus(self, a, b):
        return self.vec("ADD", a, b)

    def minus(self, a, b):
        return self.vec("SUBTRACT", a, b)

    def scale(self, a, b):
        return self.vec("SCALE", a, b)

    def rotate(self, a, rot):
        return self.out("FunctionNodeRotateVector", a, rot)

    def euler(self, vec):
        return self.out("FunctionNodeEulerToRotation", vec)

    def compose(self, first, second):
        return self.out("FunctionNodeRotateRotation", first, second)

    def inverse(self, rot):
        return self.out("FunctionNodeInvertRotation", rot)

    def choose(self, test, yes, no, kind="FLOAT"):
        return self.out("GeometryNodeSwitch", test, no, yes, input_type=kind)

    def pick(self, mode, values, kind="FLOAT"):
        result = values[0]
        for i, value in enumerate(values[1:], 1):
            result = self.choose(self.eq(mode, i), value, result, kind)
        return result

    def transform(self, geo, offset=None, rot=None, scale=None):
        return self.out("GeometryNodeTransform", geo, offset, rot, scale)

    def combine(self, geometries, instances=False):
        n = self.node("GeometryNodeGeometryToInstance" if instances else "GeometryNodeJoinGeometry")
        for geo in reversed(geometries):
            self.connect(n.inputs[0], geo)
        return n.outputs[0]

    def finish(self, geo):
        self.node("NodeGroupOutput", geo)
        # Arrange columns by dependency depth. Keep intermediate arithmetic collapsed.
        depths, rows = {}, defaultdict(int)
        for n in self.tree.nodes:
            depths[n] = 0
        for link in self.tree.links:
            depths[link.to_node] = max(depths[link.to_node], depths[link.from_node] + 1)
        for n, depth in depths.items():
            n.hide = n.type in {"MATH", "VECT_MATH", "SWITCH", "COMBXYZ", "SEPXYZ"}
            n.location = (depth * 230, -rows[depth])
            rows[depth] += 65 if n.hide else 180 + 26 * (len(n.inputs) + len(n.outputs))
            n.select = False
