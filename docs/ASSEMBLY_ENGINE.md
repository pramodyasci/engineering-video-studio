# Mechanical assembly engine (v0.3)
Use schema 2, scene "assembly". The existing CLI also supports schema 1 without changes to its job format. See projects/gearbox_assembly.json for a complete working example.

- Each component has an ID, asset catalog key, parametric overrides, local placement, optional Euler rotation (radians) and optional parent ID. The native joint sits below the placement; children follow the parent joint.
- Motion: fixed; revolute (turns, local Z); prismatic (local travel vector); screw (turns and signed lead, local Z); gear (external spur source, common module/nominal pitch center distance); follow (source rotation). Motion eases over normalized time 0 to motion_end.
- Separation uses a placement-frame offset, normalized start and end after motion, and optional return_start/return_end. Source coupling remains defined; this is a prescribed assembly sequence, not a dynamic engagement solver.
- Section uses an axis X/Y/Z, local offset and retained side. Blender Exact Boolean applies a static cut to the visual asset, with topology check.
- Camera is orthographic. All component box corners must remain in frame. AABB overlap candidates are warnings; allow_overlap pairs are user-declared intended overlaps, not collision approval.
- Units are consistent project units, not manufacturer dimensions. These are conceptual visual assets: exact tooth contact, pressure angle, material load, mesh interference and CAD tolerance certification are not supplied.
- Optional build123d adapter (Python, not Blender) uses its own native fixed, revolute and linear joints. Install only if needed with pip install ".[cad]". CAD/STEP import into an assembly and generic constrained mechanism solving are not yet integrated.

## Verification
See verified_smoke_test_v03.json and unit_test_result_v03.txt. The 12-frame 384x216 smoke video verifies the native render and encode pipeline, not visual production quality. It intentionally uses only four samples and exhibits noise. A conservative AABB warning identifies input_gear and output_shaft; confirm actual mesh clearance before claiming collision-free motion. The full scene uses 96 samples at 960x540 and optional external denoising. Native denoising failed because the installed Blender build lacks OpenImageDenoise; no external OIDN executable was found. The full production video has not been rendered.

Open assets/examples/Gearbox_Assembly.blend to inspect the saved 72-frame scene. Its assembly validation checked 504 component-frame channels. The independent joint_smoke.json example additionally checks parented fixed, prismatic, screw, revolute and return motion (48 component-frame channels), using baked screw motion to avoid a same-object driver dependency cycle. See assembly_validation_v03.json and joint_validation_v03.json.
A selected end-frame review image (docs/previews/Gearbox_Review.png) was rendered at 960x540 with 96 samples in 40.71 seconds. Visual inspection shows clearer parts and cut faces, but visible residual grain on reflective steel and floor. It is not yet acceptable as premium final output.
