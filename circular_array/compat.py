"""Isolate the Blender 5.2 modifier RNA transition."""

import bpy

SCHEMA = "circular_array_v2_1"


def is_array(mod):
    return (
        mod.type == "NODES" and mod.node_group is not None and mod.node_group.get("ca_schema") == SCHEMA
    )


def current(obj):
    if obj:
        return next((m for m in reversed(obj.modifiers[:]) if is_array(m)), None)


def binding(mod, key):
    ident = mod.node_group["ca_inputs"][key]
    if bpy.app.version >= (5, 2, 0):
        return getattr(mod.properties.inputs, ident), "value"
    return mod, f'["{ident}"]'


def read(mod, key):
    owner, prop = binding(mod, key)
    if owner == mod:
        return owner[mod.node_group["ca_inputs"][key]]
    return getattr(owner, prop)


def write(mod, key, value):
    owner, prop = binding(mod, key)
    if owner == mod:
        owner[mod.node_group["ca_inputs"][key]] = value
    else:
        setattr(owner, prop, value)
    mod.id_data.update_tag()
