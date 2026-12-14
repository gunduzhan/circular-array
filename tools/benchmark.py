"""Blender dependency graph timing. Does not measure drawing or rendering."""

import bpy
import sys
from pathlib import Path
from statistics import median
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from circular_array.builder import attach  # noqa: E402
from circular_array.compat import write  # noqa: E402


def rss():
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes

        class Memory(ctypes.Structure):
            _fields_ = [
                ("cb", wintypes.DWORD),
                ("faults", wintypes.DWORD),
                ("peak", ctypes.c_size_t),
                ("working", ctypes.c_size_t),
                ("extra", ctypes.c_size_t * 6),
            ]

        mem = Memory()
        mem.cb = ctypes.sizeof(mem)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(mem), mem.cb)
        return round(mem.working / 2**20, 1)
    return "n/a"


obj = bpy.context.object
start = perf_counter()
mod = attach(obj)
bpy.context.view_layer.update()
print("Cold build ms", round(1000 * (perf_counter() - start), 2))
first = len(bpy.data.objects), len(bpy.data.node_groups)
for count in (100, 1000, 10000, 100000):
    write(mod, "count", count)
    times = []
    for i in range(30):
        start = perf_counter()
        write(mod, "start", i * 0.1)
        bpy.context.view_layer.update()
        times.append((perf_counter() - start) * 1000)
    print(
        count,
        "median ms",
        round(median(times[3:]), 3),
        "p95 ms",
        round(sorted(times[3:])[25], 3),
        "RSS MiB",
        rss(),
    )
    assert first == (len(bpy.data.objects), len(bpy.data.node_groups))
print("PASS 120 updates, no growth in objects or node groups")
