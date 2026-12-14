<div align="center">

# Circular Array 2.0

**Build layered rings, repeat a motif along a path, or turn one step into a spiral staircase.**

[Download the extension](https://github.com/gunduzhan/circular-array/releases/latest/download/circular_array-2.0.0.zip) · [Türkçe](docs/README.tr.md) · [Artist guide](docs/guide.md) · [Release notes](CHANGELOG.md)

<a href="examples/rosette.blend"><img width="49%" src="images/rosette.gif" alt="Faceted teal, gold and vermilion petals expanding from three rings to six"></a>
<a href="examples/staircase.blend"><img width="49%" src="images/staircase.gif" alt="Helical staircase rising around a central column"></a>
<a href="examples/curve.blend"><img width="49%" src="images/curve.gif" alt="Alternating teal and gold links twisting along a Bézier path"></a>
<a href="examples/turbine.blend"><img width="49%" src="images/turbine.gif" alt="A turbine changes its blade count and rotation inside a fixed housing"></a>

Blender 4.5 LTS through 5.3 · Geometry Nodes · English and Turkish · GPL-3.0-or-later

</div>

## Try it in a minute

1. Download **circular_array-2.0.0.zip** from [Releases](https://github.com/gunduzhan/circular-array/releases). Keep the ZIP intact. Disable v1 first.
2. In **Edit → Preferences → Add-ons**, open the upper-right menu and choose **Install from Disk**. Select the ZIP and enable Circular Array.
3. In Object Mode, select a mesh and press **F3 → Circular Array**. Open **N → Circular Array** to edit it.
4. Pick **Flower** from Presets. Open **Layers** and change **Count Step** or **Angle Step**. Scrub a keyframed value or edit the source mesh to update every instance.

## When to use it

Blender's [built-in Array](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/array.html?highlight=array+modifier) handles straightforward lines, arcs and circles well. Circular Array is for patterns where the rows, sources or pivot need independent control.

- **Keep the pivot separate.** Orbit an Empty without moving the source origin. Keep pieces upright, point them inward or follow the tangent.
- **Design several rings together.** Start with 8 parts and add 8 per ring. Stagger rows, adjust their rise and change their scale.
- **Mix up to eight meshes.** Cycle, alternate, weight the selection or repeat the whole arrangement. Preserve local edits as you work.
- **Hand off an editable scene.** Native nodes stay in the file. Render on a machine without the extension or bake a separate collection.
- **Check game assets before export.** Inspect triangles, shared meshes, UV presence and mirrored transforms. Bake linked objects to retain mesh sharing.

## Open the demo scenes

Each project was built and rendered in Blender 5.3. Open a file and press **Space**. The active object carries the animated modifier. Frame 25 shows the finished pattern.

| Project | What to change | Still |
|---|---|---|
| [Rosette](examples/rosette.blend) | Layers, stagger and three source meshes | [Render](images/rosette.png) |
| [Staircase](examples/staircase.blend) | Helix height, count and turns | [Render](images/staircase.png) |
| [Path study](examples/curve.blend) | Curve control points, count and rotation per step | [Render](images/curve.png) |
| [Turbine](examples/turbine.blend) | Vane count, start angle and pitch | [Render](images/turbine.png) |

## Documentation

[Patterns, migration and limitations](docs/guide.md) · [Workflow research](docs/research.md) · [Benchmarks and tests](docs/quality.md) · [Contributing](CONTRIBUTING.md)

Created by **Gunduzhan Gunduz**. The original 2025 version was developed with Cursor. Version 2 was developed with Codex. [License](LICENSE)
