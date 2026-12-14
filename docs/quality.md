# Verification guide

## Measured on Windows x64 with Blender 5.3.0

The basic cube test in [benchmark.py](../tools/benchmark.py) edits Start Angle and forces a dependency graph update. It excludes rendering and viewport drawing. Timings vary with load and hardware.

The first graph build and evaluation took 1.26 s. Subsequent arrays reuse the node group. Across 120 parameter changes the object and node group counts stayed constant.

| Instances | Median update | 95th percentile | Blender working set |
|---:|---:|---:|---:|
| 100 | 1.36 ms | 27.13 ms | 214.8 MiB |
| 1,000 | 1.43 ms | 6.02 ms | 216.5 MiB |
| 10,000 | 2.47 ms | 16.11 ms | 226.5 MiB |
| 100,000 | 10.72 ms | 53.69 ms | 263.3 MiB |

These numbers describe one development run. Working set includes Blender. High-poly inputs, modifiers and realized geometry can increase memory use significantly.

## Reproduce

Run from the repository root with Blender on PATH. For the legacy test, fetch the v1.0 tag.

```sh
python tests/legacy.py
blender -b --factory-startup --python-exit-code 1 -P tests/integration.py
blender -b --factory-startup --python-exit-code 1 -P tests/export.py
blender -b --factory-startup --python-exit-code 1 -P tools/benchmark.py
mkdir -p dist
blender -b --factory-startup --command extension build --source-dir circular_array --output-dir dist
blender -b --factory-startup --command extension validate dist/circular_array-2.0.0.zip
```

The integration suite uses disposable factory scenes. It checks distributions, counts, transformations, curve handling, presets, duplicate isolation, source order, linked and unique mesh data, UVs, scene safety and reload. The GLB test checks six nodes sharing one mesh, vertex texture coordinates, material assignment and translations. It does not exercise an external game engine.

For a GUI check run `blender --factory-startup -P tests/ui_smoke.py` in a separate process with an empty .cache directory available. The script opens the sidebar, exercises Undo and Redo, switches modes, saves a diagnostic screenshot and exits. Do not run inside a working scene.

The modifier interface uses [RNA inputs from Blender 5.2](https://developer.blender.org/docs/release_notes/5.2/python_api/) and ID properties on older releases. Any socket changes must preserve saved identifiers or use a new schema. Existing user graphs must never be regenerated in place.
