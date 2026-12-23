# Engineering Asset Library v0.2

## Design contract
- All 50 assets are original conceptual geometry; units are Blender scene units, not known real-world dimensions. Set a consistent conversion for measured CAD when needed.
- Default pivot is local origin; nominal rotation/insertion axis is +Z. Side-facing geometries such as elbow and rod may need an additional local rotation to match a particular assembly.
- All objects have material assignments; steel, aluminium, bronze, rubber and blue painted steel are PBR visual presets, not measured material data.
- Separate rigid parts are individually named and parented in each collection. When animating individual assembly subparts, append the collection and animate those meshes/empties rather than instance the whole collection as one indivisible object.
- Parameters: diameter and length for all variants; count for gear teeth, rolling elements, screw ridges, spokes, bolts or vanes where meaningful. CLI rejects unsupported count changes. For extreme dimensions, individual profiles may become invalid; parameterization is intended for reasonable visual ranges. Some features are intentionally stylized.
- External spur gears use sampled nominal involute flanks and simplified root transitions. Helical/herringbone use twisted profiles; bevel/internal/rack/worm/sprocket are conceptual visual shapes. Teeth, thread fits, seal surfaces, fluid bores, pressure and load ratings are not certified.
- Bearing races are simplified; angular/tapered variants approximate shape, not contact-angle/load geometry. T-junctions and flange bolts are separate overlapping components rather than exact Boolean fluid passages/drilled holes. Ball valve ball is illustrative and its port is not modelled. Threads are raised helices, not measured thread profiles. Turbine blades are artistic, not aerodynamic designs.
- Validation: closed edge topology, consistent directed edges, positive signed volume, finite coordinates, nondegenerate polygons, Blender mesh validity and successful reopening. This does not establish absence of self-intersections, high-detail mechanical clearance, manufacturing tolerance, or material/physics accuracy.

## Asset Browser
In Blender, open the provided library blend. Asset Browser collections are tagged by category and engineering/parametric. File > Append > Collection imports an asset in other scenes. To use the Asset Browser across projects, configure the repository's assets/library folder as a local Asset Library in Blender Preferences. Gallery instance locations are for preview only and do not modify local collection origins.

## Integration from a Blender Python script
```python
import sys
sys.path.insert(0, "/path/to/engineering-video-studio")
from blender_modules.asset_bridge import collection_asset, instance
collection, pivot, parts = collection_asset("spur_24", {"diameter": 2.2, "count": 30})
gear = instance(collection, (0, 0, 1))
gear.rotation_euler.z = 0.2
```
For a custom asset configuration, create new collection via the bridge; regenerate rather than non-uniform scaling if actual feature proportions should change. Use the defined kinematics module to drive the pivot in a scene. For precise mesh-to-mesh contact, use a verified mechanical design and collision checks before rendering.

## Validation
See asset_validation_v02.json for component-level counts and bounds; unit_test_result_v02.txt for tests. The gallery was rendered with Workbench to inspect shapes; the showcase uses Cycles and is an un-denoised review still, not final video quality. Example shaft assembly uses nominal visual clearances and deterministic translation; no collision certificate.

## Example assembly
Open `assets/examples/Shaft_Assembly.blend` and play frames 1–72. The shaft is fixed; the bearing, gear and washer separate along the common Z axis. This is an illustrative exploded view, not a complete operating transmission. The evaluated transform and camera framing checks are recorded in `assembly_validation_v02.json`. The rendered final frame is `previews/Shaft_Assembly.png` (raw Cycles review still).
