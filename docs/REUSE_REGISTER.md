# Reuse register
Living feature-by-feature log. Check this document and AGENTS.md before implementing a new subsystem.

| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Component generation | EVS v0.2 asset catalog | Reuse existing 50 asset definitions; tested default/resized and Blender asset collections. |
| Mechanical motion math | EVS kinematics module | Reuse gear_angle, screw_travel and smoothstep, rather than duplicating formulas. |
| Transform evaluation/parents | Blender native object transforms and mathutils | Use native dependencies and parenting; Blender 4.3.2 installed/tested. |
| Direct drives and coupling | Blender F-curves, drivers, constraints | Use baked native F-curves for prescribed staged motion; native property drivers for proportional gear relationships. Screw translation uses existing screw math and baked F-curves because a same-object driver caused a Blender dependency cycle. |
| Section views | Blender Exact Boolean modifier | Use local-plane cutter for existing meshes; inspect actual cut result. Not CAD certification. |
| True CAD joint placement | build123d joints (installed 0.10.0) | Use optional adapter for rigid/revolute/linear joint placement; separate process from Blender runtime. |
| CAD assembly constraints | CadQuery assembly solver (installed 2.7.0) | Available future adapter for CAD constraint solving; do not write another nonlinear solver; no integration claim. |
| 3D transform library | pytransform3d in Phase 3 pack | Useful reference for robotics; not installed in current Python, Blender mathutils already solves current need. |
| IK chains | IKPy / Modern Robotics, previously collected | Retain as references for later robotic templates; avoid installing before needed. |
| Renderer and QA | EVS v0.1/0.2 CLI, Blender Cycles, FFmpeg | Reuse existing resume and video validation pipeline for new assembly jobs. |

Primary sources:
- https://docs.blender.org/manual/en/latest/animation/drivers/index.html
- https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/booleans.html
- https://build123d.readthedocs.io/en/v0.10.0/how_to/joints.html
- https://cadquery.readthedocs.io/en/stable/assy.html
- https://github.com/dfki-ric/pytransform3d

No Phase 1–5 archives were downloaded again for v0.3. Only application glue, schema, tests and original examples are new.

Validation: 18 unit tests passed, including native build123d revolute and linear joints. The twelve-frame Blender gearbox video decoded successfully; 84 component-frame channels checked (maximum error 8.43e-7). Static Exact Boolean retained a manifold sleeve mesh. One conservative bounding-box candidate remains for the input gear and output shaft. The noisy four-sample smoke is not production quality.
The 72-frame scene checked 504 component-frame channels; a separate joint smoke checked 48 channels without dependency-cycle warnings. A native denoising trial failed (Blender build lacks OIDN), so the example uses higher samples and optional external denoising rather than a new custom denoiser.

## v0.4 optional upstream candidates (2026-12-24)
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Fast parametric geometry / mesh diagnostics | Sculta (formerly Forma), https://github.com/wrong-nebula/sculta (GPL-3.0) | Accepted for evaluation as an isolated optional executable; preserve existing 50 assets, CAD adapters and Blender path. Upstream documents CLI/MCP and GLB export. Not installed or tested; no speed claim. |
| Cinematography planning | AustinZ21 cinematic-skills, https://github.com/AustinZ21/cinematic-skills (MIT) | Accepted for evaluation; adapt shot-director guidance into project-specific shot specifications that call existing native Blender animation. Correct and validate skill metadata on a local copy after obtaining it. Not installed or tested. |
| 2.5D depth and finishing | cinematic-skills still-to-film (MIT; separate dependency/model terms) | Optional use for establishing/background shots only; do not substitute estimated depth for dimensionally accurate CAD, full 3D components or physical motion. CPU deep-model cost and dependency licenses must be measured/reviewed. |
Source(s) inspected: upstream README, skill documentation and cinematic-skills NOTICE. No existing copy found in workspace. HTTPS git access failed certificate validation. See [evaluation gates](OPTIONAL_INTEGRATIONS.md); do not add mandatory dependencies or vendor upstream code before those pass.
