# Roadmap
## v0.1 — functional foundation
- Config and deterministic scene construction; original impeller template.
- Native frame renderer, resumable pipeline, encoding and machine QA.
- Python math tests and short Blender smoke test.
## v0.2 — reusable assets (initial implementation complete)
- CAD/STEP import with geometry/version/units contracts and licensed asset manifests.
- Fifty original parametric visual assets and aligned shaft assembly example implemented; full gearbox template remains planned.
- Mesh clearance tests and path validation; reference-source metadata.
- Separate signal overlay from realistic fluid solver.
## v0.3 — mechanical assembly engine (initial implementation)
- Permanent reuse-first guideline and tested native Blender assembly, gear drivers and section views.
- Optional build123d native joint adapter; full CAD import and constraint solving remain pending.
- Original nominal gearbox with staged separation; overlap warnings require engineering review.
## v0.4 — cinematic rendering and hybrid geometry (initial implementation verified)
- Native Cycles controls, eased native camera arc and part-local metallic roughness.
- Tested standalone OIDN 2.3.3 CPU and FFmpeg spatial NLMeans, preview and 1080p/4K job profiles.
- Optional pinned Sculta GLB sleeve import, native three-shot camera direction, and a verified four-second hybrid preview.
- Production-length 30s 1080p render, 4K test, and owner visual approval still pending.
## v0.5 — production templates and quality gates (initial implementation verified)
- Three reusable engineering templates (gear train, screw travel, conceptual rotor/stator), four render profiles, native per-shot adaptive sample settings, estimated and actual render budgets with opt-in native-worker deadline.
- Native cutaway and safe-header explanatory labels/legend; FFmpeg black-frame/luma review checks and final native video QA. Human visual/engineering review remains required.
- Scene, validation and per-frame version/byte receipts; successful one-frame repair and full-cache resume. Full physics bake/distributed cache remains future work.
- 33 passing local unit tests; three native 2s smoke clips plus one 3s Sculta/OIDN preview (72 native frames, 420 sampled transform checks). CI workflow defined, not remotely executed.
- See [v0.5 evidence](V05_VALIDATION.md). Full 30-second production 1080p and 4K tests from v0.4 still pending.
## v0.6 — visual fidelity and engineering effects (initial implementation)
- Optional precision metal finish and native Cycles HDR color/albedo/normal guides with external OIDN; benchmark against existing LDR filter.
- Two new model-driven production templates: incompressible area-mean duct flow and exact axial heat diffusion; five templates total, original 50 assets preserved.
- Explicit scientific units, conservation and PDE checks, native tracer/field frame validation and model-derived labels. Not CFD/FEA.
- See [v0.6 evidence](V06_VALIDATION.md); owner review and full HD/4K gates remain.

## v0.7 — CPU performance and production queue (initial implementation)
- CPU native 1080p 24 FPS with 6/10/8 samples, lower bounces/adaptive floor, persistent data and measured standalone OIDN LDR.
- Separate wide-shot cinematic optics from sharp technical details; HDRI and five 3-point material light rigs.
- Sequential resilient queue, native and selected-frame hash checks, exact STEP single-solid BRep import proof and ideal kinematics math prototypes.
- See [v0.7 validation](V07_VALIDATION.md). Full-length 1080p and 4K, Blender 4.0–4.2 and all light rig visual checks remain open.

## Owner's 13 mandatory production requirements
The authoritative [master requirements](MASTER_PRODUCTION_REQUIREMENTS.md) track each requested feature and release gate.
- v0.8 — exact CAD geometry and precision: full CAD assembly inputs, involute contact, tolerance and mating/clearance checks.
- v0.9 — mechanism animations: planetary, cam, belt/chain, differential, exploded/cutaway, illustrative engineering force/stress data.
- v0.10 — presentation: tracked callouts, titles/captions, optional Kokoro voiceover, rights-safe music and -16 LUFS mastering, thumbnails.
- v1.0 — visually and scientifically reviewed 30-second native 1080p showcase, complete QA and measured runtime.

## v1.0 — gated production
- Manual visual review with a quality rubric: clarity, shape accuracy, stable details, temporal noise, motion, lighting, physics assumptions, color and output consistency.
- Only claim verified capabilities; mark speculative physics as illustrative.
- Produce a 30-second engineering showcase after meeting quality gates.

## v0.4 integration checkpoint — Sculta and Cinematic Skills (2026-12-24; initial plan superseded below)
- Accepted as optional reuse-first candidates; see [Integration plan](OPTIONAL_INTEGRATIONS.md).
- Sculta (formerly Forma): evaluate as a supplementary geometry producer, not a replacement for Blender/CAD.
- Cinematic Skills: prioritize shot-director guidance for native Blender; evaluate still-to-film separately for non-technical background plates and transitions.
- Close the existing gearbox overlap review, then execute geometry round-trip and cinematic shot proof-of-concept gates before integrating code.
- Current evidence: local v0.4 implementation has 22 passing tests, a verified 24-frame 480x270 preview and a standalone 1080p review frame. Full production-length HD/4K renders and advanced physical effects remain unverified.
- Upstream install and live remote verification are blocked by certificate validation failures in this environment; no integration or benchmark claim.

## v0.4 implementation checkpoint — 2026-12-24
- **Verified:** Sculta WASM 0.4.8 installed as an isolated local runtime, pinned Git blob and version checks, strict flange and sleeve topology, matched 5+5 trial geometry comparisons, sleeve GLB import into Blender with verified scale/axes, original material/section/motion workflow.
- **Verified:** project-local MIT shot-director guidance pinned, front matter validated, explicit native camera cuts and paths with required-subject framing checks.
- **Verified:** 28 passing unit tests (including actual optional runtime and Blender-related regressions); four-second 48-frame hybrid preview at 480×270/12 FPS with OIDN and full video decode; 336 component transform checks, prior AABB candidate proven disjoint on sampled frames by XY bounding disks. Three consecutive 1080p frames also rendered and decoded at 32 samples (0.25 s).
- **Deferred:** still-to-film, full CAD assembly constraints, physically accurate contact/fluid/thermal effects, true HDR guide-pass denoising, full production 1080p/4K, and owner visual approval. No claim of 85× global video speed.
- **Next milestone:** finish the v0.4 production/visual gate before labeling v0.5 production-template work complete. See [actual v0.4 evidence](V04_VALIDATION.md).

## v0.5 checkpoint — 2026-12-24
Production workflow verified locally. Use the existing templates/quality gate as the basis for later work. Proposed next development theme: visual fidelity and engineering effects (v0.6), after owner review; evaluate physically meaningful flow/thermal/cutaway visualization and better HDR guide-pass denoising using already available upstream candidates before adding code. Do not imply a complete production-ready video studio or certified model.
