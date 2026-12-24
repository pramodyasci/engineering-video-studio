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

## v0.4 cinematic quality
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Ray-tracing denoise | Intel OIDN official 2.3.3 CPU binary | Downloaded runtime only (not source repository again); tested existing PFM/LDR adapter on actual v0.3 frame. Native Blender build did not support OIDN. Pinned observed archive hash and tested cached setup path. |
| Alternative denoise | Installed FFmpeg spatial NLMeans | Tested s=3 and s=5 on existing noisy frame; s=4 selected as moderate fallback. Avoid temporal averaging for moving mechanisms. |
| Noise controls | Blender Cycles adaptive sampling, seed, indirect clamp, native light tree | Reuse native options, disable caustics for metallic studio shot; document nonphysical approximation; no new renderer. |
| Material quality | Native Principled BSDF and existing procedural material palette | Reuse shaders with stable part-local roughness modulation and reduced bump strength; no new material system or unlicensed textures. |
| Cinematic camera | Existing native orbit helper + per-frame framing validation | Reuse existing eased orbit and native keyframes. |
| Color management | Existing Blender AgX | Keep existing built-in transform; OpenColorIO/ACES upstream references retained, no redundant color pipeline. |
| BlenderProc | Earlier Phase 5 reference | Not necessary for current native Blender scene and render workflow; do not add dependency just to duplicate scene management. |

References: https://docs.blender.org/manual/en/4.3/render/cycles/optimizations/reducing_noise.html ; https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/sampling.html ; https://ffmpeg.org/ffmpeg-filters.html#nlmeans ; https://www.openimagedenoise.org/documentation.html .

## v0.4 optional upstream candidates (2026-12-24)
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Fast parametric geometry / mesh diagnostics | Sculta (formerly Forma), https://github.com/wrong-nebula/sculta (GPL-3.0) | Accepted for evaluation as an isolated optional executable; preserve existing 50 assets, CAD adapters and Blender path. Upstream documents CLI/MCP and GLB export. Not installed or tested; no speed claim. |
| Cinematography planning | AustinZ21 cinematic-skills, https://github.com/AustinZ21/cinematic-skills (MIT) | Accepted for evaluation; adapt shot-director guidance into project-specific shot specifications that call existing native Blender animation. Correct and validate skill metadata on a local copy after obtaining it. Not installed or tested. |
| 2.5D depth and finishing | cinematic-skills still-to-film (MIT; separate dependency/model terms) | Optional use for establishing/background shots only; do not substitute estimated depth for dimensionally accurate CAD, full 3D components or physical motion. CPU deep-model cost and dependency licenses must be measured/reviewed. |
Source(s) inspected: upstream README, skill documentation and cinematic-skills NOTICE. No existing copy found in workspace. HTTPS git access failed certificate validation. See [evaluation gates](OPTIONAL_INTEGRATIONS.md); do not add mandatory dependencies or vendor upstream code before those pass.

## v0.4 verified implementation (supersedes candidate status above)
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Strict polygonal solid generation and GLB | Sculta 0.4.8 at f583f63fc70c6fd9e571703e776b871326f46931 | Optional subprocess adapter for straight_pipe sleeve only; pinned runtime version + Git blob checks; standalone strict topology/dimensions and two matched benchmarks. Runtime and GPL-3.0-or-later license remain separate in ignored tools/. Original catalog stays default. |
| GLB round trip | Blender native glTF importer + original asset bridge | Reuse native importing and existing material/collection workflow; validate welded manifold, pivot/scale/volume, and native Exact Boolean section. |
| Multi-shot direction | cinematic-skills shot-director at 0e5b3fe575740cd022d9ffdec7b7568684c885a5 + Blender camera markers/F-curves | Reuse the MIT reference (LICENSE and NOTICE preserved, validated YAML); three native shots, existing orbit reused, explicit contiguous shot ranges and framing checks. |
| AABB false positives | Existing evaluated Blender instance meshes and mathematical bounding disks | For evaluated mesh-instance candidates, show positive enclosing-disk distance on evaluated frames; keep any unresolved candidates visible. Not a general mesh intersection solver. |
| 2.5D still-to-film | Upstream guidance, no runtime | Deferred; depth inference is not engineering CAD, and extra model/runtime costs are not warranted for this scene. |
Measured benchmark and render details are in [V04_VALIDATION.md](V04_VALIDATION.md). No previous resource pack downloaded again.

## v0.5 — production templates and automated quality control
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Reusable templates | EVS 50-asset catalog, schema-2 assembly, v0.4 shot-director and gearbox project | Reuse the tested original assembly and Blender native mechanisms. Add declarative screw and rotor/stator placement, shot planning and profile factory; no new geometry engine. |
| Render planning | Measured v0.4 CPU timing, native Cycles adaptive sampling and existing worker | Transparent estimated shot budgets and actual per-shot settings/time receipts; no new renderer/scheduler. CPU and sample scaling approximate. |
| Overlay / section legend | Blender Exact Boolean section material + installed FFmpeg drawtext/drawbox and DejaVu fonts | Reuse native section faces; safe-zone projected bounds checks and screen-space labels in encoder; no new compositing engine or third-party assets. |
| Image quality screening | Installed FFmpeg blackframe, signalstats and metadata + existing PNG/MP4 QA | Native luma/black metrics and minimal shot-aware threshold logic. Human review still required, not an AI proof of photorealism/flicker. |
| Versioned render cache | Existing job fingerprint, atomic worker, CRC and resume | Extend to binary/font hashes, scene/validation receipts and per-frame PNG/settings digests. No duplicate asset store or untested distributed/physics bake manager. |
| CI | Python unittest, GitHub Actions with FFmpeg, existing headless Blender | Define workflow; local tests run, remote workflow still unverified. Isolated owner-provisioned manual runner only for native smoke. |

No extra upstream repository downloads or commercial assets. Native tools verified locally: Blender 4.3.2, FFmpeg 7.1.6 with blackframe/signalstats/metadata/drawtext/drawbox, DejaVu Sans and Mono via fontconfig; optional v0.4 OIDN and Sculta retained. See [production guide](PRODUCTION_TEMPLATES.md) and [validation evidence](V05_VALIDATION.md).

## v0.6 — visual fidelity and engineering effects
| Capability | Existing candidate | Decision / verification |
|---|---|---|
| Mean-flow visualization | EVS effects_math.FlowTravel, radius, mean_speed and native Blender animation | Reuse area-mean continuity and travel-time integration. Add explicit metric scale, model-driven color, conservative marker clearance and native frame checks. Not CFD. |
| Constricted cutaway | EVS lathe, original straight_pipe, Blender Exact Boolean | Add optional bore ratio; preserve old defaults and 50 assets. Half-segment angular phase avoids degeneracy in longitudinal section. Sculta remains constant-bore only. |
| Thermal field | EVS rod_temperature, native Blender math and color-ramp nodes | Exact single sine mode and animation of its temporal factor; no new PDE engine. SciPy available but unnecessary; scikit-fem and PyVista not installed; no solver download. |
| Surface detail | Existing machined metal plus native Blender Principled anisotropy, tangent and bump nodes | Add optional precision finish; no texture collection or proprietary materials. |
| Scene-linear denoise | Cycles native denoising store passes, Blender EXR IO, existing PFM helper and official OIDN 2.3.3 CPU runtime | Reused existing binary and native compositor; pass proof tested although native denoising not compiled in this Blender build. HDR raw/noisy albedo/normal guide path, followed by AgX. LDR outperformed HDR on one matched low-sample proxy; maintain optional HDR and established defaults. |
| Production and QA | Existing frame-plan, receipts, FFmpeg typography and QA | Add model-derived telemetry and dual raw/selected receipt validation, no second pipeline. |

No additional repo downloads, new paid service or required solver dependency. See [v0.6 evidence](V06_VALIDATION.md).

## v0.7 — CPU workflow and early precision prototypes
| Capability | Reused existing candidate | Decision |
|---|---|---|
| CPU Cycles acceleration | Native sample threshold/minimum, reduced bounce counts, persistent data, existing OIDN RT LDR | Actual matched HD benchmark; retain existing high-quality fallback. No extra dependency. |
| Optical/material presets | Blender native camera DOF, motion blur, existing HDRI + area light helper | Selective blur/DOF, sharp detail on second shot after visual comparison, five material rig presets. Steel actual frame tested. |
| Job queue | Existing schema, atomic reports, per-job raw frame and OIDN selected receipt logic | Sequential orchestration, fail incomplete, resume exact manifest; no duplicate renderer. |
| STEP | Installed CadQuery 2.7.0 / OCCT native import and tessellation; existing mesh topology/JSON checks and native Blender OBJ importer | Single-solid proof, generated original sleeve only, explicit units, source hash, volume/bound error. Assembly import/contact deferred. |
| Kinematics | Existing analytical math; standard ideal constrained angular-rate laws and harmonic follower | Pure reference helpers and unit checks, native mechanism templates deferred. |

See [CPU workflow](CPU_RENDERING.md), [STEP proof](STEP_IMPORT.md), and [owner master requirements](MASTER_PRODUCTION_REQUIREMENTS.md).
