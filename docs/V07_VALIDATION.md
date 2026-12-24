# v0.7 local validation (2026-12-24)

User's 13-item production requirements are tracked in MASTER_PRODUCTION_REQUIREMENTS.md. This is a CPU render/queue milestone with limited CAD and kinematics foundations, not the full 13-item release.

## Matched HD benchmark
Native Blender 4.3.2 / Cycles CPU, eight cloud threads, 1920x1080 actual PNG, AgX medium-high contrast, previous v0.5 hybrid gear scene, frame 18 unless noted. Both baseline and optimized samples use existing standalone OIDN 2.3.3 LDR after PNG. Baseline max 32 samples, normal bounces, min adaptive 16; optimized lower bounces (max 4, diffuse 1, glossy/transmission 2), min adaptive 2, persistent data and thresholds. Motion blur/DOF off for matched comparison. Frame 19 demonstrates next-frame render, not same-frame error comparison.

| Mode | Native seconds | OIDN seconds | Total seconds | sRGB RMSE vs denoised 32-sample proxy |
|---|---:|---:|---:|---:|
| Baseline 32 samples | 44.56 | 1.74 | 46.30 | reference only |
| Fast 6 samples first | 9.13 | 1.53 | 10.66 | 0.00780 |
| Fast 6 samples next | 8.49 | 1.69 | 10.19 | different frame |
| Fast 10 samples | 13.66 | 1.65 | 15.31 | 0.00709 |

6-sample same-frame total is about 4.34x faster (77% less wall time) on this machine, not universal. 32-sample filtered reference is not noiseless ground truth. Peak single-process RSS 632.7 MiB measured across benchmark, excludes other processes/OS; not evidence of full scene memory on 8GB user hardware. The low-sample frames preserve basic shape but retain noise spots, soft details, and require temporal review. User's reported 35 s/frame is not a controlled matched baseline. At 10–16 s/frame, 720 frames still need roughly 2–3.2 hours plus scene setup and encoding. Full production-length HD and 4K unverified.

## Integrated preset proof
Three native frames (6, 17, 18 of 48 planned) from the new cpu1080p gear template, 1920x1080, actual 6/10/10 samples, 2 adaptive floor, precision finish, AgX, steel HDRI/3-point light. Native preflight 336 component checks; projection margin about 0.103 and safe title gap 0.0276; no unresolved overlap candidates. Initial optics (0.2 shutter, f/11) visibly softened gear detail. Final optics: 0.12 shutter, f/11 on wide shot, both disabled on technical detail shot. Camera focal tracking is native focus object. Three final raw frame receipts and selected-frame OIDN/CRC/hash checks passed; repeated selected receipt check reused all three.
- Frame 6 10.724 s + 2.008 s = 12.732 s.
- Frame 17 13.756 s + 1.727 s = 15.483 s.
- Frame 18 13.971 s + 1.875 s = 15.846 s.
The final 10-sample detail still contains some speckling on metal and is not precision contact certified. Other material rig configs validated; only steel visually/native rendered in this milestone. A 3-frame excerpt is not a completed movie or temporal-quality proof. Actual 4.3.2 tested; 4.0–4.2 unverified.

## Sequential render queue
Native two-job smoke run (gear and screw, 480x270, 6 FPS, 2 seconds each), 24 frames total, both H.264 outputs fully decoded and verified. On exact manifest restart, gear reused 12/12 raw plus 12/12 selected LDR, screw reused 12/12 raw. No black frames or motion review flags; machine status review_required (manual review still needed); resume job wall times 0.69 s and 0.80 s. Unit test exercises failed-job state and same-manifest retry. Queue does not distribute jobs or certify images.

## STEP round trip
Installed CadQuery 2.7.0 (optional), original annular sleeve 40 mm outside diameter, 24 mm bore, 50 mm length. Valid OCCT BRep volume 40,212.385966 mm³ equals expected analytical volume. Native tessellation 0.03 mm and 0.1 rad angular tolerance, explicit 100 mm/scene unit: 504 welded vertices, 1008 triangles, closed manifold. Mesh volume 40,195.722197 mm³, relative difference 0.0004144 (~0.0414%); max sampled bounding difference 0.00621636 mm. Actual Blender 4.3.2 native OBJ import verified manifold, axes, dimensions 0.4000000 × 0.3998757 × 0.5000000 scene units and volume 0.0401957211 scene³. Original source BRep remains authoritative; mesh dimensions/bounds do not prove all surface tolerances/gear fit. Single-solid scope; CAD assembly integration, coordinate/tolerance requirements and contact solver are incomplete.

## Kinematics
Added independently tested ideal angular-rate reference functions: Willis planetary, harmonic cam follower lift and derivatives, open/crossed no-slip belt, ideal average sprocket ratio, and symmetric differential. Numerical checks only; no native planetary/contact/cam/belt/chain/differential mechanism films yet.

## Tests and publishing
46 local unit/integration tests passing, including optional installed CadQuery STEP fixture. No additional paid services or repo downloads. v0.6 public GitHub commit 629d01983592a6cf497ac8fcbdc5677a921f5d06 CI run 51517304388 succeeded. This v0.7 implementation is local awaiting owner approval. See actual JSON evidence under evidence/v0.7. The owner still needs to review visual quality before high-resolution production.
