# v0.4 evidence — 2026-12-24

Status: initial optional geometry and native cinematic pipeline verified. Not a production-quality release yet. Tested in the Linux cloud workspace, not the owner's PC: 9 logical CPUs, 9.76 GiB system RAM reported; Blender 4.3.2, Sculta 0.4.8 via Node 24, Intel OIDN 2.3.3, FFmpeg. No new paid services or GPU pipeline. Use the original asset catalog as the default.

## Geometry proof
Strict 64-sided polygonal fixtures passed exact matching dimensions (within numeric tolerance), topology, positive volume, closed winding and section checks. The flange is 100 × 60 × 10 mm, a center radius-12 mm bore and four radius-4 mm holes, genus 5; the sleeve has one through-hole (genus 1), with a diameter of 1720 mm and length of 720 mm in the illustrative scene's exchange convention. It is not a manufacturer's gearbox. The native Blender importer preserved the sleeve size (1.72000003 × 1.72000003 × 0.72000003 scene units), centered bounds, one named steel mesh, genus 1, manifold, positive volume 0.70551349568 scene units cubed, 256 welded vertices. Blender Exact Boolean produced the existing cutaway. Materials, pivot and animation remain native.

## Paired geometry microbenchmark
Five cold and five measured warm trials per engine per fixture, sequential, matching polygonal cuts and GLB write. Cold wall measures process launch through exit (including I/O); warm excludes first trial and uses a new Sculta session or cleared native Blender scene. Median time and sampled process-tree RSS, not incremental allocator memory. Native Blender run uses four threads. The numbers depend on the specific machine, models, settings and implementation; they do not reproduce or prove any upstream advertised speed or full film speed.

| Fixture | Engine | Cold median s | Warm median s | Cold median sampled RSS MiB | GLB bytes |
|---|---|---:|---:|---:|---:|
| Flange | Sculta | 0.210342 | 0.034406 | 71.75 | 46820 |
| Flange | Blender | 2.045554 | 0.370934 | 239.49 | 71964 |
| Sleeve | Sculta | 0.199732 | 0.015908 | 70.09 | 18568 |
| Sleeve | Blender | 1.703290 | 0.052818 | 232.34 | 28916 |

All 20 cold runs and all 20 measured warm runs succeeded, plus four warm-up runs. Cold speed ratios ≈9.72 × (flange), ≈8.53 × (sleeve); warm ≈10.78 × and ≈3.32 × respectively. Reproduce using `python benchmarks/geometry_compare.py outputs/new_geometry_benchmark` with the pinned runtime and psutil installed. The [measured report](evidence/v0.4/geometry_benchmark.json) includes every trial, hardware, GLB sizes and limits; generated geometry and image outputs are kept outside Git. These two benchmarks justify an optional adapter, not a blanket replacement for Blender or CAD.

## Actual hybrid native render
`projects/gearbox_directed_hybrid_preview.json`: 48 native frames, 12 FPS, H.264 MP4, 480 × 270, 4 seconds, 16 Cycles samples with 0.035 adaptive threshold, separate OIDN LDR denoise, 143.27 seconds measured end-to-end. [Video QA report](evidence/v0.4/hybrid_preview_qa.json) passed full decode, duration, size and frame count. SHA-256: `519cb1a0ad789724c5ab72862dbba4a2550e073c1047a0e859bcf258a0526b7c`. 28 unit tests passed, including real Sculta strict exports (optional test needs the runtime). The scene checked 336 component transforms (max channel error 8.43e-7) and native shot switches; minimum projected bounds margin 0.1242 (minimum per shot: 0.1949, 0.1258, 0.1242). Inclined or cropped shots bound only declared required subjects; framing does not guarantee visibility. Both shafts/gears have prescribed illustrative motion, not contact dynamics. The earlier input_gear vs output_shaft AABB candidate appeared at 38 frames here; evaluated enclosing XY disks prove positive clearance at those samples (minimum gap 0.215 scene units). No unapproved candidate remains in the report; allowed overlaps and inter-frame contact are not certified.

The preview is a technical proof, not a final deliverable: simplified gear teeth, a bearing close-up partly occluded by a gear, low-resolution low-sample output, display-referred denoise may soften or flicker, no overlays or audio. Still-to-film was not installed because monocular depth is not trustworthy engineering geometry and the additional model requirements are unnecessary for this task. Owner visual approval and production quality gating remain mandatory.

## Short 1080p sequence benchmark
Three consecutive native frames 44–46 from the same packed scene rendered at 1920 × 1080, 32 Cycles samples/adaptive threshold 0.05, eight Blender threads, 12 FPS. Render durations 47.806, 47.661, 52.426 seconds; Blender wall elapsed 149.716 seconds (excluding subsequent OIDN and encoding). OIDN 2.3.3 processed all three actual frames; H.264 1920 × 1080, 12 FPS, three decoded frames, 0.25 s; full FFmpeg decode succeeded. SHA-256 `63aa1ec45b91e21755866a798e0b1d7650b51a05684910779e245a369529d55a`. See [native HD benchmark evidence](evidence/v0.4/hd_excerpt.json). On this machine, a purely illustrative extrapolation from ~49 seconds/frame at these low sample settings to 720 frames is about 9.9 hours of rendering, before denoise and encoding. Production sample settings and other scenes may cost much more, and this does not benchmark the owner's PC.

Actual 1080p review frame 44 shows the cutaway and both gear shafts clearly, but the brushed-metal reflections look overly soft/blotchy at 32 samples plus LDR filtering. The earlier close-up partially occludes the bearing. Higher sample and guide-pass denoising evaluation, an improved camera angle, engineering source geometry review, and temporal quality review are needed. This is a short rendering-cost and compatibility test, not a complete HD film or quality sign-off.

Reproduce the first step after creating the hybrid preview scene (then use the existing denoise adapter and FFmpeg for frames 44–46):

    blender -b outputs/hybrid_preview/scene.blend -t 8 --python-expr 'import bpy; s=bpy.context.scene; s.render.resolution_x=1920; s.render.resolution_y=1080; s.render.resolution_percentage=100; s.cycles.samples=32; s.cycles.adaptive_threshold=0.05' --python scripts/render_frames.py -- outputs/hd_excerpt/raw_frames '[44,45,46]'
