"""Undoable tools. Ownership is explicit, never inferred from names or children."""

import bpy
from bpy.props import StringProperty, BoolProperty, IntProperty, EnumProperty
from pathlib import Path
from . import presets
from .bake import snapshot, inspect_geometry
from .builder import attach
from .compat import current, read, write
from .parameters import CHOICES


def catalog():
    if __package__.startswith("bl_ext."):
        return Path(bpy.utils.extension_path_user(__package__, path="presets"))
    return Path(bpy.utils.user_resource("CONFIG")) / "circular_array_presets"


def saved():
    return sorted(f.stem for f in catalog().glob("*.json") if f.is_file())


def preset_path(name):
    if not name.strip() or len(name) > 64 or any(c in name for c in '/\\:*?"<>|') or name.startswith("."):
        raise ValueError("Use a simple preset name")
    return catalog() / (name + ".json")


class Active:
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, ctx):
        return bool(
            ctx.mode == "OBJECT" and ctx.object and ctx.object.is_editable and current(ctx.object)
        )


class CA_OT_create(bpy.types.Operator):
    bl_idname = "object.circular_array"
    bl_label = "Circular Array"
    bl_description = "Create a live pattern on the active mesh"
    bl_options = {"REGISTER", "UNDO"}
    multiple: BoolProperty(name="Use Selected Meshes", default=True)
    legacy: BoolProperty(name="Convert Legacy Array", default=False, options={"HIDDEN"})

    @classmethod
    def poll(cls, ctx):
        o = ctx.object
        return bool(ctx.mode == "OBJECT" and o and o.type == "MESH" and o.is_editable and not current(o))

    def execute(self, ctx):
        obj = ctx.object
        if abs(obj.matrix_world.determinant()) < 1e-12:
            self.report({"ERROR"}, "Source has a zero scale axis")
            return {"CANCELLED"}
        if self.legacy:
            old = ctx.scene.get("circular_array_props")
            try:
                values = presets.legacy(old if old is not None else {})
            except (ValueError, TypeError, IndexError) as exc:
                self.report({"ERROR"}, str(exc))
                return {"CANCELLED"}
            clone = obj.copy()
            ctx.collection.objects.link(clone)
            try:
                mod = attach(clone)
                presets.apply(mod, values)
                if old is not None and isinstance(old.get("curve_object"), bpy.types.Object):
                    write(mod, "path", old.get("curve_object"))
            except Exception:
                bpy.data.objects.remove(clone, do_unlink=True)
                raise
            clone.select_set(True)
            ctx.view_layer.objects.active = clone
            self.report(
                {"WARNING"},
                "Rebuilt a copy from scene settings. Verify path, pivot, parenting and orientation",
            )
        else:
            extra = sorted(
                (o for o in ctx.selected_objects if o != obj and o.type == "MESH"), key=lambda o: o.name
            )
            if self.multiple and len(extra) > 7:
                self.report({"ERROR"}, "Select up to eight mesh sources")
                return {"CANCELLED"}
            mod = attach(obj, extra if self.multiple else ())
            curve = (
                next((o for o in ctx.selected_objects if o.type == "CURVE"), None)
                if self.multiple
                else None
            )
            if curve:
                write(mod, "path", curve)
                write(mod, "pattern", 5)
                write(mod, "align", 4)
                write(
                    mod,
                    "closed",
                    bool(curve.data.splines) and all(s.use_cyclic_u for s in curve.data.splines),
                )
        return {"FINISHED"}


class CA_OT_choose(Active, bpy.types.Operator):
    bl_idname = "circular_array.choose"
    bl_label = "Set Pattern Option"
    key: StringProperty()
    value: IntProperty()

    def execute(self, ctx):
        m = current(ctx.object)
        k, v = self.key, self.value
        if k not in CHOICES or not 0 <= v < len(CHOICES[k]):
            return {"CANCELLED"}
        if k == "center":
            if v == 2:
                pos = ctx.scene.cursor.location - ctx.object.matrix_world.translation
                if not read(m, "space"):
                    pos = ctx.object.matrix_world.to_quaternion().inverted() @ pos
                write(m, "offset", pos)
            else:
                write(m, "offset", (0.0, 0.0, 0.0))
            write(m, "anchor", v in (2, 3, 4))
        if k == "pattern" and v == 5:
            write(m, "align", 4)
        if k in {"forward", "up"}:
            other = "up" if k == "forward" else "forward"
            if read(m, other) % 3 == v % 3:
                write(m, other, (v + 1) % 3)
        write(m, k, v)
        return {"FINISHED"}


class CA_OT_edit(Active, bpy.types.Operator):
    bl_idname = "circular_array.edit"
    bl_label = "Edit Circular Array"
    action: StringProperty()
    index: IntProperty()

    def execute(self, ctx):
        o = ctx.object
        m = current(o)
        if self.action == "REMOVE":
            o.modifiers.remove(m)
        elif self.action == "DUPLICATE":
            dup = o.copy()
            dup.data = o.data.copy()
            ctx.collection.objects.link(dup)
            o.select_set(False)
            dup.select_set(True)
            ctx.view_layer.objects.active = dup
        elif self.action == "MOVE":
            i = self.index
            if not 1 < i < read(m, "slots"):
                return {"CANCELLED"}
            for prefix in ("source", "weight"):
                a, b = f"{prefix}{i}", f"{prefix}{i - 1}"
                pair = read(m, a), read(m, b)
                write(m, a, pair[1])
                write(m, b, pair[0])
        elif self.action == "RESET":
            presets.apply(m, {})
        else:
            return {"CANCELLED"}
        return {"FINISHED"}


class CA_OT_audit(Active, bpy.types.Operator):
    bl_idname = "circular_array.audit"
    bl_label = "Inspect Geometry"
    bl_description = "Check triangle count, shared mesh data, UVs and mirrored transforms"
    bl_options = {"REGISTER"}

    def execute(self, ctx):
        values = inspect_geometry(ctx, ctx.object)
        if bpy.app.background:
            self.report({"INFO"}, str(values))
        else:

            def draw(menu, context):
                for label, key in [
                    ("Instances", "instances"),
                    ("Unique Meshes", "meshes"),
                    ("Total Triangles", "triangles"),
                    ("Material Slots", "slots"),
                    ("Meshes Without UVs", "missing_uv"),
                    ("Mirrored Transforms", "mirrored"),
                ]:
                    row = menu.layout.row()
                    row.label(text=label)
                    row.label(text=f"{values[key]:,}")

            ctx.window_manager.popup_menu(draw, title="Circular Array", icon="MESH_DATA")
        return {"FINISHED"}


class CA_OT_bake(Active, bpy.types.Operator):
    bl_idname = "circular_array.bake"
    bl_label = "Bake Circular Array"
    mode: EnumProperty(
        name="Output",
        items=[
            ("LINKED", "Linked Objects", "Shared mesh per source"),
            ("OBJECTS", "Independent Objects", "Separate editable meshes"),
            ("MESH", "Single Mesh", "Combined mesh"),
        ],
    )
    parent: EnumProperty(
        name="Parent",
        items=[
            ("NONE", "None", "Flat export hierarchy"),
            ("EMPTY", "Empty", "Create a parent"),
            ("SOURCE", "Source", "Parent to the live array"),
        ],
    )
    hide: BoolProperty(name="Hide Live Array in Viewport and Render", default=False)

    def invoke(self, ctx, event):
        return ctx.window_manager.invoke_props_dialog(self, width=350)

    def draw(self, ctx):
        col = self.layout.column()
        col.prop(self, "mode")
        col.prop(self, "parent")
        col.prop(self, "hide")
        col.label(text="Creates a new collection at this frame", icon="INFO")
        if self.mode != "MESH":
            col.label(text="Limit of 10,000 separate objects")

    def execute(self, ctx):
        try:
            collection = snapshot(ctx, ctx.object, self.mode, self.parent, self.hide)
        except (RuntimeError, ValueError, TypeError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        self.report({"INFO"}, f"{len(collection.objects)} objects in {collection.name}")
        return {"FINISHED"}


class CA_OT_preset(Active, bpy.types.Operator):
    bl_idname = "circular_array.preset"
    bl_label = "Circular Array Preset"
    action: StringProperty(options={"HIDDEN"})
    name: StringProperty(name="Name", maxlen=64)
    original: StringProperty(options={"HIDDEN"})
    filepath: StringProperty(subtype="FILE_PATH", options={"HIDDEN"})
    check_existing: BoolProperty(default=True, options={"HIDDEN"})
    filter_glob: StringProperty(default="*.json;*.py", options={"HIDDEN"})

    def invoke(self, ctx, event):
        if self.action in {"IMPORT", "EXPORT"}:
            if self.action == "EXPORT":
                self.filepath = "Circular Array.json"
                self.filter_glob = "*.json"
            ctx.window_manager.fileselect_add(self)
            return {"RUNNING_MODAL"}
        if self.action in {"SAVE", "RENAME", "COPY", "DELETE"}:
            return ctx.window_manager.invoke_props_dialog(self)
        return self.execute(ctx)

    def draw(self, ctx):
        if self.action == "DELETE":
            self.layout.label(text="Delete " + self.original + "?", icon="ERROR")
        elif self.action in {"SAVE", "RENAME", "COPY"}:
            self.layout.prop(self, "name")

    def execute(self, ctx):
        m = current(ctx.object)
        a = self.action
        try:
            if a == "BUILTIN":
                presets.apply(m, presets.BUILTINS[self.name])
            elif a == "LOAD":
                presets.apply(m, presets.load_file(preset_path(self.name)))
            elif a == "IMPORT":
                presets.apply(m, presets.load_file(self.filepath))
            elif a == "EXPORT":
                path = Path(self.filepath)
                if path.suffix.lower() != ".json":
                    raise ValueError("Use a .json file for export")
                presets.save_file(path, presets.snapshot(m))
            elif a == "DELETE":
                preset_path(self.original).unlink()
            elif a in {"SAVE", "RENAME", "COPY"}:
                dest = preset_path(self.name.strip())
                if dest.exists():
                    raise ValueError("Preset already exists")
                dest.parent.mkdir(parents=True, exist_ok=True)
                if a == "RENAME":
                    preset_path(self.original).rename(dest)
                else:
                    data = (
                        presets.snapshot(m)
                        if a == "SAVE"
                        else presets.load_file(preset_path(self.original))
                    )
                    presets.save_file(dest, data)
            else:
                return {"CANCELLED"}
        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            IndexError,
            SyntaxError,
            OverflowError,
            RecursionError,
        ) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


CLASSES = (CA_OT_create, CA_OT_choose, CA_OT_edit, CA_OT_audit, CA_OT_bake, CA_OT_preset)
