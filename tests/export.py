"""Inspect the actual glTF binary, including mesh sharing and material/UV references."""

import bpy
import json
import struct
import sys
import tempfile
from pathlib import Path
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from circular_array.builder import attach  # noqa: E402
from circular_array.bake import snapshot  # noqa: E402

obj = bpy.context.object
obj.data.materials.clear()
obj.data.materials.append(bpy.data.materials.new("Bronze"))
mod = attach(obj)
coll = snapshot(bpy.context, obj, "LINKED")
bpy.ops.object.select_all(action="DESELECT")
for part in coll.objects:
    part.select_set(True)
assert all(part.data.materials[0].name == "Bronze" for part in coll.objects)
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / "array.glb"
    result = bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB")
    assert result == {"FINISHED"}
    blob = path.read_bytes()
    assert blob[:4] == b"glTF"
    size = struct.unpack_from("<I", blob, 12)[0]
    doc = json.loads(blob[20 : 20 + size])
    assert len(doc["meshes"]) == 1 and len(doc["nodes"]) == 6
    prim = doc["meshes"][0]["primitives"][0]
    assert "TEXCOORD_0" in prim["attributes"] and "material" in prim
    for n in doc["nodes"]:
        assert n["mesh"] == 0
        x, y, z = coll.objects[n["name"]].location
        assert (Vector(n.get("translation", [0, 0, 0])) - Vector((x, z, -y))).length < 1e-5
print("PASS GLB: six nodes, one mesh, material, UV and transformed locations")
