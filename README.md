# Engineering Video Studio — v0.7.0
A code-first engineering animation laboratory. Builds original 3D mechanism scenes, animates them deterministically, renders native Blender Cycles frames, optionally denoises on CPU and validates MP4 outputs. No paid software required.

## Quick start
Requirements: Python 3.10+, Blender 4.3.2 (compatible versions may work), FFmpeg with libx264, ffprobe. On Windows set executable paths explicitly if tools are not in PATH.

From the repository root:
```bash
python -m unittest discover -s tests -v
python -m engineering_studio validate projects/impeller.json
python -m engineering_studio run projects/smoke_test.json --output outputs/smoke --threads 4
python -m engineering_studio run projects/impeller.json --output outputs/impeller --threads 4
```

Run the short smoke test first. It produces eight frames at 384x216, not a finished video. The impeller project is a 72-frame, 24 FPS, 960x540 example; larger renders require time and hardware measurements. Each run generates scene.blend, raw frames, video.mp4, job.json, pipeline.log and qa_report.json. Repeat the same command to reuse existing validated PNG frames; change the output directory when changing job settings or source files.

### Optional CPU denoising
Install numpy and Pillow in your Python environment. Download the official OIDN release matching your OS and architecture from https://github.com/RenderKit/oidn/releases, extract it, and supply the executable:
```bash
python -m pip install numpy Pillow
python -m engineering_studio run projects/impeller.json --output outputs/impeller --oidn /path/to/oidnDenoise
```
This applies OIDN's display-referred LDR filter on each PNG; use native Blender HDR denoising with auxiliary passes for high-quality final work when supported. Native denoise is enabled via the project configuration value `native`, and cannot be combined with the standalone filter. No denoiser binary is committed.

## Engineering asset library (v0.2)
50 original, parameter-driven visual assets: 10 gears, 8 bearings, 10 fasteners, 8 motion components, 8 hydraulic components, and 6 turbine components. The assets are project-independent, created from reusable Python mesh functions, not downloaded manufacturer CAD. The earlier resource packs remain separate.

![Engineering asset gallery](docs/previews/Asset_Gallery.png)

Open `assets/library/Engineering_Asset_Library.blend` in Blender 4.3.2. The collection assets are marked for Asset Browser use; append collections into other projects or configure this folder as a Blender asset library. Each collection has a root pivot at the local origin and separately named rigid parts. The gallery uses instances for display without altering the source collections.

```bash
python -m engineering_studio assets list
python -m engineering_studio assets inspect spur_24 --diameter 2.2 --count 30
python -m engineering_studio assets export spur_24 --diameter 2.2 --count 30 --output outputs/gear.obj
blender -b --python-exit-code 1 --python scripts/build_asset_library.py -- outputs/asset_library --render
blender -b --python-exit-code 1 --python scripts/build_shaft_assembly.py -- outputs/shaft_assembly --render
```

The OBJ exporter writes an OBJ, MTL and JSON metadata. To customize an asset directly in Blender, use the bridge API described in [Asset Library Guide](docs/ASSET_LIBRARY.md). The collection library is editable mesh geometry, not a live parametric UI; regenerate with different arguments when dimensions change. Default and resized mesh tests verify closed oriented edge topology and positive volume for each individual part. This is not interference or manufacturing certification.

## Master development guideline
[AGENTS.md](AGENTS.md) is mandatory: inventory existing project resources, check native and upstream alternatives, verify compatibility and rights, test a proof of concept, reuse existing solutions, then write only missing glue. Record decisions in [Reuse Register](docs/REUSE_REGISTER.md).

## Mechanical assembly engine (v0.3)
Declarative assemblies reuse the original asset generators and Blender's native object hierarchy, F-curves, drivers and Exact Boolean. Supported joint modes: fixed, revolute, prismatic, screw, external spur gear and rotational follow. Staged separation and optional return, static section views, nominal gear pitch validation, frame-by-frame channel validation and conservative overlap warnings.
```bash
python -m engineering_studio validate projects/gearbox_assembly.json
python -m engineering_studio run projects/gearbox_smoke.json --output outputs/gearbox_smoke
python -m engineering_studio run projects/gearbox_assembly.json --output outputs/gearbox_full --threads 4
```
The last command renders a three-second 960x540 sequence at 96 samples with optional external denoising; the full sequence has not been rendered. The optional build123d adapter provides CAD joint placement outside Blender. See [Assembly engine](docs/ASSEMBLY_ENGINE.md) for limitations and schema.

## Cinematic rendering (v0.4)
Native Cycles rendering, part-local machined-metal roughness, eased camera arc, adaptive sampling, fixed or animated seed, indirect clamping and two CPU denoising options. The official standalone OIDN 2.3.3 CPU runtime is tested. FFmpeg spatial NLMeans remains a no-extra-install fallback; no artificial frames or temporal averaging are used.

Run bash scripts/setup_oidn_linux.sh on Linux x86-64 (reuses existing archive), install the optional denoise Python dependencies, then run projects/gearbox_cinematic_1080p.json with --oidn pointing to the official executable. Start with projects/gearbox_cinematic_preview.json for a cheaper preview. See [Cinematic rendering guide](docs/CINEMATIC_RENDERING.md) for full-resolution settings, validation and limitations.

### Optional geometry and directed shots
[Sculta 0.4.8](docs/SCULTA.md) is an optional, separately obtained geometry runtime; the original Blender asset catalog remains the default. A strict sleeve GLB round trip and matched flange/sleeve benchmarks passed. The project-local MIT [shot-director reference and native camera contract](docs/SHOT_DIRECTION.md) support explicit camera cuts, orbit, dolly and stationary-angle shots. The three-shot hybrid example is `projects/gearbox_directed_hybrid_preview.json`. See the [v0.4 evidence and quality gates](docs/V04_VALIDATION.md).

## Production templates and automated quality control (v0.5)
Three reusable original engineering templates: gear train and bearing cutaway, ideal screw travel, and conceptual rotor/stator stage. Generate schema-2 jobs, choose smoke/preview/1080p/4K profiles, estimate per-shot native rendering cost and run the existing renderer with frame receipts, safe labels, and FFmpeg image QA.

    python -m engineering_studio templates list
    python -m engineering_studio templates create gear_train --profile smoke --output outputs/job.json
    python -m engineering_studio plan outputs/job.json
    python -m engineering_studio run outputs/job.json --output outputs/template_render --max-estimated-seconds 120 --render-timeout-seconds 180

See [Production templates and quality gates](docs/PRODUCTION_TEMPLATES.md) and [v0.5 evidence](docs/V05_VALIDATION.md). Machine checks do not substitute for owner visual/engineering review; the 30-second 1080p and 4K quality gates remain.

## Visual fidelity and engineering effects (v0.6)
Two additional native scientific templates: Venturi continuity with speed-colored moving markers and a longitudinal cutaway, and exact one-dimensional axial heat diffusion with a calibrated false-color field. Precision machined metal and optional Cycles scene-linear color/albedo/normal guided CPU OIDN are integrated with the existing production workflow. The 50-asset catalog is preserved; this is not CFD or FEA.

    python -m engineering_studio templates create venturi_flow --profile preview --output outputs/flow.json
    python -m engineering_studio templates create heat_diffusion --profile preview --output outputs/heat.json
    python -m engineering_studio plan outputs/flow.json

See [engineering effects and practical workflow](docs/ENGINEERING_EFFECTS.md) and [v0.6 evidence](docs/V06_VALIDATION.md). The HDR-guided option is experimental; current profile defaults remain unchanged.

## CPU-first production, CAD and motion foundations (v0.7)
New CPU-focused native 1080p 24 FPS Cycles profile (6/10/8 samples, external OIDN LDR, selective cinematic blur/DOF), five HDRI/three-light material presets, sequential resumable queue with selected-frame receipts, single-solid CadQuery STEP prototype and ideal planetary/cam/belt/chain/differential math. See [CPU render workflow](docs/CPU_RENDERING.md), [STEP import proof](docs/STEP_IMPORT.md), [owner's 13 production requirements](docs/MASTER_PRODUCTION_REQUIREMENTS.md), and [validation](docs/V07_VALIDATION.md). Native 4.3.2 tested, not yet other Blender releases. Full CAD assembly validation, detailed contact, full-length HD, tracked labels/audio and thumbnail production remain milestone gates.

## Architecture
| Module | Function |
|---|---|
| blender_modules/geometry.py | Parametric cylinders, rings, bevels, mesh primitives |
| blender_modules/materials.py | Procedural PBR metallic materials |
| engineering_studio/kinematics.py | Slider-crank, four-bar, ideal gear ratio, screw, explosion easing |
| engineering_studio/effects_math.py | Area-conserving mean-flow model, heat equation mode, ballistic trajectories |
| blender_modules/cinematic.py | Camera orbit, three light rigs, HDRI world, AgX Cycles profiles |
| scripts/build_scene.py | Original impeller model, rigid rotor animation, staged cover lift, optional decorative tracer overlay |
| scripts/render_frames.py | Render individual native PNG frames, atomically write each |
| engineering_studio/cli.py | Validate config, build, resume render, optional denoise, encode and verify |
| engineering_studio/templates.py | Reusable original shot/job factory |
| engineering_studio/production.py | Per-shot budgets, receipt cache, annotation contract |
| engineering_studio/engineering_effects.py | Explicit units, validated flow and heat models |
| blender_modules/engineering_effects.py | Native marker animation and analytical shader field |
| blender_modules/hdr_guides.py | Optional scene-linear EXR / OIDN RT HDR adapter |
| engineering_studio/quality.py | FFmpeg shot-aware luma/black-frame screening |
| engineering_studio/qa.py | PNG CRC/dimensions, MP4 dimensions/FPS/frame count and full decode |
| tests/test_core.py | Unit tests for math, config and file integrity |

## Phase status
1. Parametric modelling: 50 reusable original visual assets, configurable mesh generators and OBJ export. CAD/STEP import integration planned.
2. Materials: procedural PBR materials plus CC0 HDRI. Expanded material library planned.
3. Mechanical animation: declarative assembly system, six motion modes, native drivers and local section views. Conservative overlap warnings, not certified tooth contact or exact mesh collision checks.
4. Visual effects: native area-mean continuity with cutaway, analytical axial heat diffusion, and earlier artistic tracers. Full CFD, FEA, liquid, smoke and fire bakes are not implemented/verified.
5. Rendering: Cycles, lighting, camera, packed HDRI, optional CPU denoiser. Production-length 1080p/4K benchmark remains.
6. Integration: five reusable production templates, local automated QA and CI definition. Human visual review, remotely verified CI and production-length render gates remain.

## Scope
The impeller is an illustrative concept, not a manufacturer-verified design. The cyan tracers are qualitative artistic markers, not a simulated velocity field. Visual inspection remains required. File checks do not prove physical accuracy, lack of collisions or absence of flicker. No script, narration, music or publishing automation is included.

Large upstream archives from the earlier resource packs are not duplicated in this repository. See [upstream resources](docs/UPSTREAM_RESOURCES.md) and [roadmap](docs/ROADMAP.md). Original code is MIT-licensed; HDRI is CC0 and upstream third-party terms retain their own licenses.
