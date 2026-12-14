"""Exercise the actual Blender sidebar and undo history in a disposable GUI process."""

import bpy
from pathlib import Path
import sys
import traceback
import os

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import circular_array as ca  # noqa: E402

ca.register()


def steps():
    ctx = bpy.context
    ctx.preferences.filepaths.save_version = 0
    ctx.preferences.filepaths.temporary_directory = str(ROOT / ".cache")
    ctx.object.scale = (0.19, 0.17, 0.4)
    area = next(a for a in ctx.screen.areas if a.type == "VIEW_3D")
    space = area.spaces.active
    space.show_region_ui = True
    space.overlay.show_overlays = False
    region = next(r for r in area.regions if r.type == "UI")
    yield 1
    region.active_panel_category = "Circular Array"
    bpy.ops.ed.undo_push(message="Before Circular Array")
    assert bpy.ops.object.circular_array() == {"FINISHED"}
    bpy.ops.ed.undo_push(message="With Circular Array")
    yield 1
    bpy.ops.ed.undo()
    assert not ca.operators.current(ctx.object)
    bpy.ops.ed.redo()
    assert ca.operators.current(ctx.object)
    yield 0.6
    for mode in range(6):
        bpy.ops.circular_array.choose(key="pattern", value=mode)
        area.tag_redraw()
        yield 0.25
    bpy.ops.circular_array.preset(action="BUILTIN", name="Chandelier")
    bpy.ops.circular_array.choose(key="center", value=1)
    region.active_panel_category = "Circular Array"
    area.tag_redraw()
    yield 0.8
    bpy.ops.screen.screenshot(filepath=str(ROOT / ".cache" / "panel.png"))
    print("PASS Sidebar, undo and redo", flush=True)
    yield 0.3


sequence = steps()


def tick():
    try:
        return next(sequence)
    except StopIteration:
        bpy.ops.wm.quit_blender()
    except Exception:
        traceback.print_exc()
        sys.stderr.flush()
        os._exit(1)


bpy.app.timers.register(tick, first_interval=1.0)
