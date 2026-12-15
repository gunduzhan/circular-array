# SPDX-License-Identifier: GPL-3.0-or-later
import bpy
from . import operators, ui, translations
from .builder import update_center_gizmos

CLASSES = operators.CLASSES + ui.CLASSES


def register():
    registered = []
    try:
        for cls in CLASSES:
            bpy.utils.register_class(cls)
            registered.append(cls)
        bpy.app.translations.register(__package__, translations.messages())
        bpy.types.VIEW3D_MT_object.append(ui.object_menu)
        bpy.app.handlers.load_post.append(update_center_gizmos)
        # Blender restricts data access during registration in an open file.
        bpy.app.timers.register(update_center_gizmos)
    except Exception:
        for cls in reversed(registered):
            bpy.utils.unregister_class(cls)
        raise


def unregister():
    if bpy.app.timers.is_registered(update_center_gizmos):
        bpy.app.timers.unregister(update_center_gizmos)
    bpy.app.handlers.load_post.remove(update_center_gizmos)
    bpy.types.VIEW3D_MT_object.remove(ui.object_menu)
    bpy.app.translations.unregister(__package__)
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
