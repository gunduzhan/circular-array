<div align="center">

# Circular Array

Build layered rings, spiral staircases and repeating patterns along curves in Blender.

**[Download v2.0.0](https://github.com/gunduzhan/circular-array/releases/download/v2.0.0/circular_array-2.0.0.zip)** · [Example scenes](https://github.com/gunduzhan/circular-array/releases/download/v2.0.0/circular_array-examples-5.3.zip) · [Guide](docs/guide.md) · [Türkçe](docs/README.tr.md)

<a href="examples/rosette.blend"><img width="49%" src="images/rosette.gif" alt="Faceted teal, gold and vermilion petals expanding from three rings to six"></a>
<a href="examples/staircase.blend"><img width="49%" src="images/staircase.gif" alt="Helical staircase rising around a central column"></a>
<a href="examples/curve.blend"><img width="49%" src="images/curve.gif" alt="Alternating teal and gold links twisting along a Bézier path"></a>
<a href="examples/turbine.blend"><img width="49%" src="images/turbine.gif" alt="A turbine changes its blade count and rotation inside a fixed housing"></a>

Blender 4.5 LTS–5.3 · Geometry Nodes · English & Turkish

</div>

## Example scenes

Open a scene in Blender 5.3 and press **Space** to play the animation. Jump to frame **25** to see the finished pattern.

| Scene | What to try | Preview |
|---|---|---|
| [Rosette](examples/rosette.blend) | Stagger the petals and add more to each ring. | [Render](images/rosette.png) |
| [Spiral staircase](examples/staircase.blend) | Adjust the height and number of turns. | [Render](images/staircase.png) |
| [Curve study](examples/curve.blend) | Bend the path or change the twist between links. | [Render](images/curve.png) |
| [Turbine](examples/turbine.blend) | Change the blade count and pitch. | [Render](images/turbine.png) |

## Features

- **Layered patterns** — Control count, spacing, angle and height across rings.
- **Multiple sources** — Cycle through up to eight meshes or give each a selection weight.
- **Flexible pivots** — Arrange parts around an Empty without moving their origins.
- **Editable output** — Keep live instances or bake linked objects, independent objects or a single mesh.

## Quick start

1. Disable v1 if installed. In **Edit → Preferences → Add-ons**, choose **Install from Disk** and select the extension ZIP.
2. In Object Mode, select a mesh and press **F3 → Circular Array**.
3. Open **N → Circular Array**. Try the **Flower** preset and adjust **Layers → Angle Step**.

Created by **Gunduzhan Gunduz** · [Release notes](CHANGELOG.md) · [Benchmarks](docs/quality.md) · [License](LICENSE)
