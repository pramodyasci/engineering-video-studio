# v0.5 production templates and quality control

The production layer generates ordinary schema-2 JSON jobs with optional production settings. It calls the same 50-asset catalog, assembly builder, Blender native camera markers, Exact Boolean, Cycles worker and FFmpeg encoder verified in prior versions. No generative interpolation, paid service, new geometry engine or asset repository download. All examples are original illustrative concepts, not certified CAD, contact dynamics, CFD or rated machinery.

## Generate and plan a job

Run from the repository root (the existing Blender assets and base gearbox project are reused):

    python -m engineering_studio templates list
    python -m engineering_studio templates create gear_train --profile smoke --output outputs/job.json
    python -m engineering_studio plan outputs/job.json
    python -m engineering_studio run outputs/job.json --output outputs/render --threads 4 --max-estimated-seconds 120 --render-timeout-seconds 180

The factory never overwrites an existing job file. Native geometry is the default. Optional gear-only Sculta: --geometry sculta at template creation, --sculta-runtime tools/sculta-v0.4.8 on run; see SCULTA.md. The pinned shot guidance applies.

| Template | 3 chronological shots | Engineering scope |
|---|---|---|
| gear_train | Establish shafts; gear mesh; staged lift/bearing cutaway | 24-tooth driver/12-tooth follower, ideal opposite rotation at 2× follower speed. Orange identifies section face. Actual contact and fits unverified. |
| screw_travel | Establish nut and bolt; thread and nominal lead; axial travel | Prescribed 1.5 turns and 0.24 scene units/turn = 0.36 scene units displacement. Not a threaded-contact solver. |
| rotor_stator | Establish axial stage; rotating row; illustrated stator separation | Prescribed rotor rotation, cutaway casing, fixed stator during operation. No flow, thrust or efficiency simulation. |

The original three plus the two v0.6 effects templates reuse existing asset families and palette. See [engineering effects](ENGINEERING_EFFECTS.md) for the model contracts and optional hdr_oidn mode. Edit validated generated JSON to change component dimensions, motion, lights and shot vectors, then rerun geometry/camera/engineering review. Changing duration stretches prescribed motion and shot rhythm; a 30s template clip is not a complete educational script.

## Per-shot sampling and budget profiles

| Profile | Frame size | FPS | Default duration | Samples (three shots) | Denoise |
|---|---|---:|---:|---|---|
| smoke | 480×270 | 6 | 2s | 6 / 8 / 10 | off |
| preview | 480×270 | 12 | 4s | 16 / 24 / 24 | FFmpeg NLMeans |
| 1080p | 1920×1080 | 24 | 4s | 128 / 192 / 160 | standalone OIDN |
| 4k | 3840×2160 | 24 | 4s | 192 / 256 / 224 | standalone OIDN |

Use --seconds 30 (integer 2–120) at creation for a longer animation. Default HD duration is deliberately four seconds to avoid unexpected expensive renders. --denoise oidn changes preview denoising; pass official executable with --oidn. Native denoise needs compatible Blender. Plan before HD/4K, especially on CPU-only hardware.

Budget model: coarse pixel-count × sample-count scale from v0.4's three-frame 1080p 32-sample CPU excerpt (49.30 s/frame; eight threads). 1.5s/frame floor approximates overhead. This is not calibrated across scenes, machines, adaptive settings or library versions; excludes scene build, denoise, encode. --max-estimated-seconds rejects jobs exceeding the estimate before creating the output folder. --render-timeout-seconds bounds native worker wall time for one invocation (scene build, external LDR denoising, encoding excluded; the v0.6 integrated HDR guide pass is included). Timeout may leave some completed receipts; repeat same job to resume. Measured native seconds per shot are reported after rendering.

## Automated checks and human review

- Reuse schema, nominal gear pitch/part topology, native Exact Boolean, evaluated component transforms, camera markers/framing and conservative overlap warnings. Gate stops on unresolved unapproved AABB candidates, not allowed illustrative assembly overlaps. No certification of arbitrary mesh contact or in-between sample motion.
- Reserve a screen-space annotation header; check projected bounds of explicitly required subjects every frame. FFmpeg draws concise title and detail / section legend using DejaVu Sans / Mono. No synthetic frames. Optional non-required parts, occlusion and typography still need manual review. Only 16:9 format and bounded safe ASCII labels in this milestone.
- Fingerprint includes config, scene source and asset bytes, chosen executable hashes, thread setting and resolved font hash where fontconfig exists. Packed scene and validation JSON have hash receipts. Every native frame has a per-shot receipt (time, actual samples/adaptive threshold, job/PNG hash). Existing PNG CRC/dimensions plus receipt determine reuse. Changed config/source/tool identity needs a new output folder. Invalid individual frames rerender. If cached scene/validation differs while frames exist, fail closed instead of mixing scene versions. Post-process again to avoid stale denoised frames. Runtime shared-library/OS differences are not fully captured. This is a job-local cache, not a distributed render farm or physics bake cache.
- Native FFmpeg blackframe and signalstats on selected clean/downscaled frames before labels: a 98%-dark frame at luma threshold 32 blocks encoding; near-static intervals (luma difference <0.18 for at least 0.45 s) and mean-luma jump >=22 flag review. Shot boundaries excluded from adjacent-frame checks. These heuristics can mistake dark scenes or subtle motion, and cannot certify absence of shimmer or flicker. Final MP4 receives full decode, resolution, FPS/frame count checks.
- production_report.json records estimate, actual per-shot times, frame cache count, quality flags and pending manual rubric. qa_report.json records encoded integrity and separate production status. File pass does not mean visual approval. Incomplete/failed attempts cannot become approved by the automated gate. Manual review covers source geometry/motion, occlusion, clarity, realism, temporal artifacts, cuts, assumptions and sources. No audio or publication automation.

## CI

.github/workflows/quality.yml defines Python unit and native FFmpeg tests on GitHub-hosted Ubuntu for push/PR. Optional manual headless Blender check requires an owner-provisioned isolated self-hosted Linux runner labeled evs-blender-4-3 with Blender 4.3.2, Python, FFmpeg and fonts. No untrusted PR execution on self-hosted runner. Workflow defined, not yet executed remotely. Local native integration is the current proof. Do not incur paid compute.

## Production gate remaining

The v0.4 full-length 1080p/4K visual/performance gates are still pending. This milestone builds the production workflow and validation system; preview tests do not approve all template motion, cinematic photorealism, high-res temporal stability, 30s film production, physical simulation or manufacturer geometry.
