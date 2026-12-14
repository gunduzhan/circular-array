"""Contextual sidebar. All editable values point at the modifier itself."""

import bpy
from .compat import current, binding, read
from .operators import saved
from .parameters import CHOICES, SPECS
from .presets import BUILTINS


def choice_menu(key):
    def draw(self, ctx):
        m = current(ctx.object)
        for i, label in enumerate(CHOICES[key]):
            icon = "CHECKMARK" if i == read(m, key) else "NONE"
            op = self.layout.operator("circular_array.choose", text=label, icon=icon)
            op.key, op.value = key, i

    return type("CA_MT_" + key, (bpy.types.Menu,), {"bl_label": SPECS[key][0], "draw": draw})


class CA_MT_patterns(bpy.types.Menu):
    bl_label = "Presets"

    def draw(self, ctx):
        for name in BUILTINS:
            op = self.layout.operator("circular_array.preset", text=name)
            op.action, op.name = "BUILTIN", name
        self.layout.separator()
        for name in saved():
            op = self.layout.operator("circular_array.preset", text=name, icon="FILE")
            op.action, op.name = "LOAD", name


def field(layout, m, key, label=None):
    label = label or SPECS[key][0]
    if key in CHOICES:
        row = layout.split(factor=0.42)
        row.label(text=label)
        row.menu("CA_MT_" + key, text=CHOICES[key][read(m, key)])
    else:
        layout.prop(*binding(m, key), text=label)


class CA_PT_main(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Circular Array"
    bl_label = "Circular Array"
    bl_context = "objectmode"

    def draw(self, ctx):
        layout, o = self.layout, ctx.object
        layout.use_property_decorate = False
        m = current(o)
        if not m:
            if not o or o.type != "MESH" or not o.is_editable:
                layout.label(text="Select an editable mesh", icon="INFO")
                return
            row = layout.row()
            row.scale_y = 1.4
            row.operator("object.circular_array", text="Create Array", icon="MOD_ARRAY")
            if len(ctx.selected_objects) > 1:
                layout.label(text="Selected meshes become sources")
                layout.operator("object.circular_array", text="Active Mesh Only").multiple = False
            if ctx.scene.get("circular_array_props") is not None or o.parent:
                layout.separator()
                layout.operator(
                    "object.circular_array", text="Convert Legacy Array", icon="FILE_REFRESH"
                ).legacy = True
            return
        if "ca_inputs" not in m.node_group or not all(k in m.node_group["ca_inputs"] for k in SPECS):
            layout.label(text="Modified node interface", icon="ERROR")
            return
        layout.enabled = o.is_editable

        def get(k):
            return read(m, k)

        def fields(area, *keys):
            for k in keys:
                field(area, m, k)

        def panel(key, label):
            head, body = layout.panel("ca_v2_" + key, default_closed=True)
            head.label(text=label)
            return body

        row = layout.row(align=True)
        row.menu("CA_MT_patterns", icon="PRESET")
        row.operator("circular_array.preset", text="", icon="ADD").action = "SAVE"
        row.operator("circular_array.edit", text="", icon="LOOP_BACK").action = "RESET"
        fields(layout, "pattern", "method")
        mode = get("pattern")
        field(layout, m, ("count", "distance", "gap")[get("method")])
        if mode == 5:
            fields(layout, "path", "closed", "offset_unit")
            field(layout, m, "travel" if get("offset_unit") else "factor")
            if not get("path") or get("path").type != "CURVE":
                layout.label(text="Choose a curve", icon="ERROR")
        else:
            if not (get("anchor") and mode < 2 and get("center") > 0):
                field(layout, m, "radius", "Diameter" if get("diameter") else "Radius")
            if mode == 1:
                fields(layout, "sweep")
            if mode == 2:
                fields(layout, "ry", "ellipse")
            if mode == 3:
                fields(layout, "end", "golden")
            if mode == 4 or (mode == 3 and not get("golden")):
                fields(layout, "turns")
            fields(layout, "start", "axis")
            if mode in (3, 4):
                fields(layout, "height_mode", "height")
        fields(layout, "clockwise", "align")
        area = panel("center", "Center & Alignment")
        if area:
            if mode != 5:
                fields(area, "center")
                if get("center") == 4:
                    fields(area, "pivot")
                    if not get("pivot"):
                        area.label(text="Choose a center object", icon="ERROR")
                if get("center") > 0 and mode < 2:
                    fields(area, "anchor")
                if get("center") == 2:
                    op = area.operator("circular_array.choose", text="Resample Cursor")
                    op.key, op.value = "center", 2
                fields(area, "offset", "space", "diameter")
            if get("align") not in (0, 5):
                fields(area, "forward", "up")
        area = panel("sources", "Sources")
        if area:
            fields(area, "slots", "source_mode")
            area.label(text=o.name, icon="MESH_DATA")
            for i in range(get("slots")):
                if i:
                    row = area.row(align=True)
                    field(row, m, f"source{i}", str(i + 1))
                    if i > 1:
                        op = row.operator("circular_array.edit", text="", icon="TRIA_UP")
                        op.action, op.index = "MOVE", i
                    ref = get(f"source{i}")
                    if not ref or ref == o or ref.type != "MESH":
                        area.label(text="Choose another mesh", icon="ERROR")
                if get("source_mode") == 3:
                    field(area, m, f"weight{i}")
            if get("source_mode") in (2, 3):
                field(area, m, "seed")
        if mode != 5:
            area = panel("rings", "Layers")
            if area:
                fields(area, "rings", "step", "more", "phase", "rise", "growth", "stagger")
        area = panel("transform", "Transform")
        if area:
            fields(area, "scale", "rotation", "twist")
            if mode < 3:
                fields(area, "height_mode", "height")
        area = panel("random", "Variation")
        if area:
            field(area, m, "random")
            if get("random"):
                fields(area, "seed", "position_jitter")
                if mode != 5:
                    fields(area, "radius_jitter", "angle_jitter")
                fields(area, "rotation_jitter", "scale_jitter", "uniform", "skip")
        area = panel("presets", "Manage Presets")
        if area:
            row = area.row(align=True)
            for a in ("IMPORT", "EXPORT"):
                row.operator("circular_array.preset", text=a.title()).action = a
            for name in saved():
                row = area.row(align=True)
                row.label(text=name)
                for a, icon in (("RENAME", "GREASEPENCIL"), ("COPY", "DUPLICATE"), ("DELETE", "TRASH")):
                    op = row.operator("circular_array.preset", text="", icon=icon)
                    op.action, op.original, op.name = a, name, name
        if mode != 5:
            field(layout, m, "gizmos")
        field(layout, m, "realize")
        for i in range(1, get("slots")):
            ref = get(f"source{i}")
            if not ref or ref == o or ref.type != "MESH":
                layout.label(text="Check Sources", icon="ERROR")
                break
        if not get("method") and not (get("random") and get("skip")):
            layers = 1 if mode == 5 else get("rings")
            first, step = get("count"), get("more")
            count = sum(max(1, min(100000 // layers, first + step * i)) for i in range(layers))
            layout.label(text=f"{count:,} ×  ·  {layers}L", icon="MOD_ARRAY")
        layout.operator("circular_array.audit", icon="INFO")
        row = layout.row(align=True)
        row.operator("circular_array.edit", text="Duplicate", icon="DUPLICATE").action = "DUPLICATE"
        row.operator("circular_array.bake", text="Bake…", icon="MESH_DATA")
        layout.operator("circular_array.edit", text="Remove Array", icon="X").action = "REMOVE"


def object_menu(self, ctx):
    self.layout.operator("object.circular_array", icon="MOD_ARRAY")


CLASSES = tuple(choice_menu(key) for key in CHOICES) + (CA_MT_patterns, CA_PT_main)
