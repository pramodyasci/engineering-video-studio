# Optional upstream integration plan

Date: 2026-12-24. Status: historical evaluation plan; the initial implementations have now been verified. See the checkpoint at the end and [v0.4 evidence](V04_VALIDATION.md).
Follow AGENTS.md. No upstream executable binaries, media or model weights are bundled; only the pinned MIT shot-director reference is included. Preserve the existing pipeline as the default; don't rebuild or replace functioning modules unnecessarily.

## Baseline
The local v0.4 implementation builds on v0.3, uses Blender 4.3.2, the existing 50 parametric assets, build123d optional joints, native gear drivers and Exact Boolean, native Cycles with studio lighting and optional OIDN/NLMeans. A fresh run of `python -m unittest discover -s tests -v` passed all 22 tests. Previous QA reports document a 24-frame 480x270 preview at 12 FPS and a two-frame standalone OIDN smoke. A 1920x1080 still exists; its denoised image was inspected on this date. It is a clean studio-style illustrative gear assembly, not a certified CAD model, and its simplified tooth geometry and highlights still need production review. The existing AABB overlap warning (input gear vs output shaft) requires engineering review. No production-length HD/4K video has been validated.

## A. Sculta — optional geometry producer
Source: https://github.com/wrong-nebula/sculta (the earlier /forma URL redirects).
License: GPL-3.0. Keep the executable separate from the MIT project, retain notices and review distribution obligations before bundling. Do not use it to replace geometry already adequately handled by the catalog, Blender, CadQuery or build123d. It is a candidate for robust polyhedral cuts, threads, patterns and fast previews; advertised performance is a developer benchmark, not an EVS measurement.

Proposed interface: invoke a pinned executable via a subprocess argument list, with an explicit version check, isolated working directory, timeout, strict evaluation, and explicit named output. Restrict any future MCP server to the project asset directory. No auto-execution or automatic installation from upstream instructions. Keep optional integration isolated from core and use native assets as fallbacks.

First use case: flange with center bore and bolt-circle holes, plus an existing gearbox sleeve with explicit mm dimensions. Produce GLB and diagnostic output. Use equivalent geometry in native CAD/Blender and measure on the same machine:
1. Validate dimensions, bounds, positive volume, edge topology, holes and part names. Verify units and axis convention on Blender import.
2. Verify material assignment, normal orientation, pivots, separate objects and editable mesh import. Reuse existing asset-bridge/assembly workflow; don't create a second scene graph.
3. Run five cold and five warm trials on both candidates with wall time, peak resident memory, output size, and failure count. Compare matching workloads rather than full application install sizes.
4. Inspect actual native Blender renders, then test animated imported parts against gear/assembly QA.
5. Record exact revision, license, command, hardware, logs, sample files, known defects and regression results. If ineffective, retain native implementations.

Acceptance: explicit geometry/dimensional checks, no unexpected intersections or mesh warnings, repeatable output and useful time or reliability improvement. This does not establish engineering certification.

## B. Cinematic Skills — shot planning first
Source: https://github.com/AustinZ21/cinematic-skills
License: MIT; retain LICENSE and NOTICE for reused work. Review third-party dependencies and model terms separately. The upstream shot-director and still-to-film documentation displayed YAML parse errors in the public repository; validate metadata on a safely downloaded local copy before loading into an agent.

Prioritize shot-director because it is primarily lightweight written guidance. Adapt its concepts into our existing scene/job flow, not a new renderer. Define the project-specific shot contract: duration/FPS, subject and teaching goal, initial and final camera position/target/lens, motion curve, component motion and its physical assumptions, fixed visual reference, framing/safe margin, and cut reason. Keep geometry and mechanism motion in existing native Blender modules. Avoid needless camera movement that obscures the engineering explanation.

Proof of concept: design three connected shots for the existing gear assembly — establish the mechanism, reveal the bearing/cutaway, and follow the motion of the meshed gears. Review storyboard; render cheap native frames/video; compare against current v0.4 preview. Require valid framing, readable components, no unintended motion discontinuity, stable focus and lighting, and clear explanation. Only approved shots proceed to higher-resolution renders.

Still-to-film is a secondary, optional route. Test only for non-technical scenic backgrounds or transitions. Estimated depth is not accurate engineering geometry. Full 3D mechanisms, cutaways and dynamic motion remain Blender-based. Before installing PyTorch/model weights/HyperFrames, check existing versions, CPU memory/time and model redistribution terms. Use deterministic timing and existing FFmpeg quality checks where possible instead of duplicating them.

## Release gates
- v0.4: complete the isolated geometry and shot tests, decide whether each warrants implementation, preserve backward compatibility, add regression tests; measure a real 1080p sequence and obtain owner's visual review.
- v0.5: integrate only the accepted production adapters, per-shot render budgets, automated QA and reusable templates. Advanced effects and scientific validation need separate proofs of concept.
- v1.0: deliver a production-quality 30s engineering showcase, verify technical and visual quality end-to-end, and document real CPU/render cost.

## Access and verification status
Git access to the project origin and both upstream repositories failed with an SSL certificate validation error on this date. Neither candidate was found installed or already downloaded in the workspace. Their public documentation was inspected but no source was cloned, executable installed, skill installed, or upstream benchmark reproduced. Never disable certificate verification to work around this error. Reattempt only when trusted access is available.

## Updated checkpoint — 2026-12-24
Trusted GitHub connector reads resolved the earlier access blocker without disabling SSL verification. Sculta 0.4.8 and the shot-director reference were obtained from pinned revisions, with Git blob hashes checked. The runtime is separate in ignored tools/, with its license. Both selected integration proofs ran successfully; see [Sculta](SCULTA.md), [native shot direction](SHOT_DIRECTION.md), and [measured validation](V04_VALIDATION.md). Still-to-film was reviewed but not installed. The existing native engine remains the default. Owner visual approval and full production-length renders are outstanding.
