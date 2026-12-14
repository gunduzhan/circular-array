# Artist guide

## Start with a mesh

Use Object Mode with a local, editable mesh active. F3 → Circular Array, Object → Circular Array and the N-panel all create the same modifier. Selecting a curve as well switches to Follow Curve. Other selected meshes become sources. Use Active Mesh Only to ignore the rest of the selection.

Open **N → Circular Array** for the labeled controls. The modifier stores the values, including numeric menu indices. Hover a numeric property and press I to keyframe it. Blender's viewport gizmos must also be enabled to see the handles. Duplicate makes an independent source mesh. Remove Array removes just the selected modifier.

## Three useful setups

**Concentric fasteners.** Select one bolt. Choose Object Origin as center, set Count to 8 and Radius to 2. In Layers, set Layers to 3, Count Step to 8, Radius Step to 1 and enable Stagger. The rows contain 8, 16 and 24 pieces. Change Alignment to Orbit to rotate each bolt with its position.

**External pivot.** Place an Empty at the desired center. Choose Global space, Z, Center → Object and pick the Empty. Keep First Position derives the radius and start direction from the projected center. With zero start angle, height and jitter the first position stays fixed. Choose Orbit for a rotating assembly or Fixed for upright parts. Choose 3D Cursor to sample its current location. Use Resample Cursor after moving it. Manual is a source-relative offset in the selected coordinate system.

**A repeating chain.** Select two meshes and a curve, with a mesh active. Choose Follow Path, forward Y, up Z and Rotation per Step of 90° on Y. Move the additional source aside or hide it from renders yourself. For Repeat Group the relative source positions are part of the motif.

## Distribution controls

- Circle and full ellipses omit the duplicate endpoint. Open arcs and helices include the last sample. The first point starts on the negative X side of the pattern plane. Axis selects its normal.
- Ellipse uses independent radii and equal parameter angles. Spacing along an eccentric ellipse varies. Spiral interpolates between two radii. Phyllotaxis uses golden-angle increments and a square-root radius. Helix maintains its radius. Set a nonzero height for a multi-turn helix to separate the turns.
- Follow Curve samples total evaluated length across splines. Separate splines can introduce jumps. Use Loop Path on a cyclic path. Open-path offsets trim from the start for positive values or the end for negative values. Closed offsets wrap. A missing or zero-length path passes through the input.
- Count is exact within the safety limits. Spacing estimates the count from path length and the requested interval. Fit estimates spacing from the active source's scaled bounding-box diagonal plus Gap. Estimates use the base layer and projected run for spirals and helices. They do not check collisions.
- The active mesh stays first. Additional sources start in alphabetical order. Move an extra source up to reorder it. Sequential cycles the list. Alternating uses the first two. Random and Weighted Random use the seed. Zero total weight selects the active mesh. Repeat Group repeats the arrangement together.
- Variation can perturb positions, angle, radius, rotation and scale and skip samples. A fixed seed repeats for a given Blender version and sample index. Blender may change random sequences across versions.

## Deliver a model

**Inspect Geometry** counts the evaluated mesh instances, unique mesh data, triangle budget, material slots, meshes without UV layers and mirrored transforms. UV presence does not guarantee a good unwrap. This is a frame snapshot.

Bake requires the live modifier to be last in the stack. Each bake creates a new collection and leaves the original live. Hide it for both viewport and render in the bake dialog if desired. Otherwise the two results overlap.

| Output | Choose it for |
|---|---|
| Linked Objects | Repeated modular assets that should share geometry |
| Independent Objects | Editing or sculpting each piece separately |
| Single Mesh | A single combined asset or downstream mesh editing |

For a flat game export, bake Linked Objects with Parent set to None. Select only the baked collection's objects and export selected objects. Check the importer for material grouping, UV sets, collision and instancing. Shared data in Blender does not guarantee a particular engine batching mode.

## Limits and migration

- The live system caps the points in each layer at 100,000 divided by the layer count. The separate-object bake limit is 10,000. Mesh memory also depends on source complexity. Keep Realize Geometry off until required.
- Mesh sources and standard curve paths are supported. Avoid cyclic references, zero scales, nested instance-only sources and sheared source hierarchies. Linked bake rejects sheared output transforms. Try independent objects instead.
- Node groups are shared. Make a node group single-user before customization. Changing the generated group's input interface can break sidebar bindings.
- Built-in presets reset pattern controls and retain scene object references. The plus button saves a named user preset. Manage Presets can import, export, rename, copy and remove user JSON presets. File changes are external to Blender undo.
- Keep a backup of v1 files. Disable v1 before enabling v2. Select the intended source mesh and use Convert Legacy Array when scene settings or a parent are available. This creates an approximate copy. v1 stored settings per scene, so individual centers, parenting, randomized values and rotations may require adjustment. Nothing is converted when opening a file. To recover a v1 preset, import the original simple Python assignment file. The importer reads literal values only.
