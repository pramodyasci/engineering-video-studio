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
## v0.4 — production quality
- Benchmark 30s at 1080p, compare native denoise and CPU fallback.
- Render budget and per-shot adaptive sample plan, temporal artifact review.
- Compositing/cutaway overlays, labels, typography, scientific legend.
- Add CI unit tests and headless integration tests on suitable runners.
- Develop asset reuse, scene versioning and cache/bake management.
## v1.0 — gated production
- Manual visual review with a quality rubric: clarity, shape accuracy, stable details, temporal noise, motion, lighting, physics assumptions, color and output consistency.
- Only claim verified capabilities; mark speculative physics as illustrative.
- Produce a 30-second engineering showcase after meeting quality gates.

## v0.4 integration checkpoint — Sculta and Cinematic Skills (2026-12-24)
- Accepted as optional reuse-first candidates; see [Integration plan](OPTIONAL_INTEGRATIONS.md).
- Sculta (formerly Forma): evaluate as a supplementary geometry producer, not a replacement for Blender/CAD.
- Cinematic Skills: prioritize shot-director guidance for native Blender; evaluate still-to-film separately for non-technical background plates and transitions.
- Close the existing gearbox overlap review, then execute geometry round-trip and cinematic shot proof-of-concept gates before integrating code.
- Current evidence: local v0.4 implementation has 22 passing tests, a verified 24-frame 480x270 preview and a standalone 1080p review frame. Full production-length HD/4K renders and advanced physical effects remain unverified.
- Upstream install and live remote verification are blocked by certificate validation failures in this environment; no integration or benchmark claim.
