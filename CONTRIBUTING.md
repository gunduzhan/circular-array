# Contributing

Start with the [verification guide](docs/quality.md). Include a small test for any change to selection, transforms, file safety, baking or distribution. Keep custom code out of saved drivers and avoid global scene handlers.

Use Python 3.11 compatible syntax. Run Ruff 0.14.10 with `ruff check circular_array tools tests` and `ruff format --line-length 106 circular_array tools tests`. Use Blender's extension builder for distribution. The ZIP should contain the contents of circular_array only.

To regenerate an example, run `blender -b --factory-startup -P tools/gallery.py -- rosette` with Blender 5.3. Other subjects are turbine, staircase and curve. Run `python tools/gifs.py` with Blender and FFmpeg on PATH to regenerate the four GIFs. These commands replace generated files.

Use [Issues](https://github.com/gunduzhan/circular-array/issues) for reproducible defects. Mention the Blender version, OS, source transforms and the smallest set of steps that demonstrate the problem.
