# Owner's master production requirements (13 items)
Adopted 2026-12-24. This controls later milestones, with AGENTS.md reuse-first policy. Target original global engineering explainers, CPU-only/no extra paid compute where possible. Do not mark completed until native proof, measured quality and documented limitations.

| # | Requirement | Initial implementation/status | Release gate |
|---|---|---|---|
| 1 | Cycles CPU preset, low samples and OIDN | v0.7 cpu1080p (6/10/8), low adaptive floor, bounce limits, persistent data, existing OIDN LDR; matched 1080p benchmark | 30s native scene across mixed materials at target cost and inspected temporal quality; no universal seconds/frame guarantee |
| 2 | Native 1080p, AgX, motion blur, depth of field | v0.7 actual three-frame native HD excerpt; selective sharp detail shots | Full motion/camera cut review and fine features readable; no interpolation |
| 3 | HDRI and 3-point lights per material | v0.7 steel/aluminium/bronze/rubber/mixed presets; steel native verification | Compare representative actual examples for each rig with matched exposure and material reference |
| 4 | CadQuery/STEP exact CAD input | v0.7 optional single-solid BRep reader and native OBJ round-trip prototype; exact BRep remains source, render tessellation only | v0.8 CAD-source provenance, units, axes, per-solid tessellation, full assembly/multi-solid handling and explicit orientation/tolerances |
| 5 | Gear involute, contact and tolerance checks | existing nominal external involute profile and pitch arithmetic; NOT contact validated | v0.8 exact flank/root CAD, interference/clearance/backlash over sampled cycle with documented tolerance and untested cases |
| 6 | Assembly constraints, shafts, bearings, clearances | existing native hierarchy/joints and conservative checks; build123d adapter | v0.8 CAD mating, concentricity, axial offsets, bearing and fit constraints; actual interference/clearance evidence |
| 7 | Planetary, cam, belt/chain, differential | v0.7 numerical kinematics functions tested, not integrated mechanism animations | v0.9 native templates with independent sampled motion/contact assumptions, no-slip and ratio tests |
| 8 | Exploded and cutaway/section templates | v0.3–v0.6 native sample separation and Exact Boolean cutaways; several templates | v0.9 reusable generalized variants, staged teardown/return, visibility and valid topology |
| 9 | Force/load arrows and stress color | planned; never claim FEA from a decorative overlay | v0.9 units, directions, measured or explicit illustrative input; scientific legend, data provenance and no false solver claims |
| 10 | Titles, captions, tracked callouts | fixed annotation header and model-derived labels done v0.5–v0.6 | v0.10 native projected tracked subject points, occlusion/edge checks, accessible typography, safe overlay and captions |
| 11 | Voiceover, captions, music, Kokoro, -16 LUFS | planned; Kokoro not installed/tested; no generated music/narration in current deliverables | v0.10 owner-approved voiceover, authorized local music or original Sound-generated music, synchronized captions, measured integrated loudness target -16 LUFS and true peak ceiling -1 dBTP; do not obtain protected music or bypass rights |
| 12 | Thumbnail generator | planned | v0.10 approved native stills, typography, readability at small sizes, no misleading engineering claims |
| 13 | Blender 4.0–4.3, resumable queue, QA frames | v0.7 sequential queue over existing validated per-job frames; selected LDR and HDR receipts; 4.3.2 tested only | verify same jobs with actual 4.0/4.1/4.2/4.3 binaries and report version results, queue interruption/repair and native end-to-end quality checks |

## Milestones after v0.6
- v0.7 CPU rendering and queue. First validate a practical HD preset, fallback to standard high sampling for reflective or precision-detail scenes. Single-solid CAD and ideal motion math prototypes prepare later releases.
- v0.8 engineering precision: integrate CAD sources and unit manifests; first prove real gear/bearing/shaft fit and contact/gap checks using existing CAD kernels. No certification based solely on mesh topology or pitch ratios.
- v0.9 mechanism animation and engineering signal overlays: use validated CAD/mechanism motion, explanatory force and stress views with explicit assumptions.
- v0.10 production presentation: captions, tracked callouts, optional Kokoro voiceover/caption/audio mastering and thumbnails. Preserve evidence and music rights. Use existing FFmpeg/native Blender capabilities.
- v1.0 gated production: 30-second native 1080p showcase with reviewed imagery, measured runtime, end-to-end QA, approved engineering claims. 4K is optional high-budget profile; production-length test remains open. Validate on actual user CPU/memory or accurately report cloud-only measurements.

No paid service, no speculative speedup promises, no unverified model or compatibility claims.
