# When does a radial tool earn a place in Blender?

Product notes • 15 December 2026

For a row of bolts or a straightforward arc, start with Blender's [Array modifier](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/array.html?highlight=array+modifier). It already provides circle and curve layouts, distance and count, alignment, seeded variations, realization and merging. The [5.0 release notes](https://developer.blender.org/docs/release_notes/5.0/modeling/) document the change from legacy workflows. [Circular Stacker](https://extensions.blender.org/add-ons/circular-stacker/) and [Easy Arrangement](https://extensions.blender.org/add-ons/easy-arrangement/) also cover common arrangement tasks.

Circular Array 2 focuses on a narrower job. Keep the original transform and art direction while iterating on several related rings, alternating parts and exporting the result.

## Evidence and decisions

These are qualitative signals. Forum threads describe problems in particular versions and do not establish current bugs, market size or willingness to pay.

| Workflow | Evidence | Design choice and verification |
|---|---|---|
| Rotate a composition around a page center without moving its origins | [Blender Artists, January 2026](https://blenderartists.org/t/face-card-problem-is-there-a-non-destructive-way-to-create-radial-symmetry-with-multiple-objects/1626569), [developer discussion](https://devtalk.blender.org/t/geometry-nodes-assets-blender-5-0/42334?page=4), [December 2026 question](https://www.reddit.com/r/blenderhelp/comments/1yav1yz/how_do_you_rotate_the_meshes_around_an_empty_with/) | Separate pivot from alignment. Use Object or World Origin, Keep First Position and Orbit. Test off-origin sources with negative, nonuniform scale. |
| Keep fixtures vertical or aim chairs at a focal point | [5.1 rotation report](https://projects.blender.org/blender/blender/issues/157069), [inward-facing array question](https://www.reddit.com/r/blender/comments/1v1ktvj/circle_array_with_object_pointing_towards_the/) | Separate Fixed, Inward, Outward, Tangent and Follow Path. Expose signed forward axes and local rotation correction. |
| Create concentric rows with different counts | [Mechanical hole pattern](https://blender.stackexchange.com/questions/31961/how-to-distribute-objects-in-a-circular-pattern-on-a-surface-radial-array-pola), [spacing and performance discussion](https://blenderartists.org/t/are-you-using-the-new-array-modifier-based-on-nodes/1627297) | Count Step, Scale Step, stagger and per-layer phase. Live Fit uses a conservative source bound. Test exact counts and report measured evaluation times. |
| Art direct a repeating chain | [Blender 5 chain discussion](https://blenderartists.org/t/blender-5-0-how-to-rotate-array-modifier-to-make-a-chain/1622400) | Twist each successive element and mix several source meshes. Sample the evaluated path with [Sample Curve](https://docs.blender.org/manual/en/4.5/modeling/geometry_nodes/curve/sample/sample_curve.html). |
| Turn a pattern into editable assets | [Separate objects request](https://www.reddit.com/r/blenderhelp/comments/1puqcj3/can_you_turn_an_array_into_seperate_objects/), [shared instance workflow](https://www.reddit.com/r/blender/comments/1uqmkmu/free_blender_addon_to_convert_array_and_mirror/) | Preserve a live original. Offer independent meshes, linked objects or a combined mesh. Verify the saved file with the extension disabled. |
| Keep game asset repetition cheap | [Blender glTF exporter](https://docs.blender.org/manual/en/5.3/addons/scene_gltf2.html), [Unreal Engine instanced static mesh guide](https://dev.epicgames.com/documentation/unreal-engine/instanced-static-mesh-component-in-unreal-engine) | Inspect total triangles, mesh reuse, UV presence, material slots and mirrored transforms. Read a real GLB to check shared mesh indices. GPU instancing and draw calls still depend on the importer, materials and engine setup. |

## Cross-application references

- [3ds Max Array](https://help.autodesk.com/cloudhelp/2026/ENU/3DSMax-Modifiers/files/GUID-93B54B3B-CD5C-4D2D-8499-C1F2F1B1DEB2.htm) groups distribution methods by shape. The sidebar reveals only relevant controls. The spiral branch includes golden-angle phyllotaxis.
- [Cinema 4D Cloner](https://help.maxon.net/c4d/2025/en-us/Content/html/OMOGRAPH_CLONER-ID_OBJECTPROPERTIES.html) separates step-based controls from overall extents. Height can be total, per turn or per step.
- [Maya MASH Distribute](https://help.autodesk.com/cloudhelp/ENU/MayaCRE-MotionGraphics/files/GUID-B718F1FE-8688-4A57-95DD-5B22C4D40F1A.htm) informed the radial and helical controls and incremental rotation.

The next useful feedback would be production scenes from environment artists, product modelers and motion designers. Reproduce each issue on a minimal scene and measure creation time, edit latency, scene portability and export fidelity. A procedural layout cannot guarantee collision-free outputs or engine performance.
