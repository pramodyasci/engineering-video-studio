# v0.6 verification checkpoint — 2026-12-24

## Evidence level
Initial native implementation and low-resolution preview validation, not owner approval or production certification. No additional repositories downloaded. Native Blender 4.3.2 / Cycles, existing FFmpeg 7.1.6 and official OIDN 2.3.3 CPU runtime; no extra spend. All 38 local tests passed (previous 33 plus five effect/receipt tests). The test suite includes all five templates and four profiles; this is config validation, not full-resolution native render completion. The prior published v0.5 GitHub Actions push run #1 (51513061852) completed successfully.

## Model checks
- Flow: 1.6 L/s, 0.108857 m/s wide inlet, 0.435430 m/s throat, ratio 4.0; travel time 4.170278 s. Maximum flux identity residual 2.22e-16 scene units cubed/s, maximum independent sampled table travel derivative relative error 0.000199432. Longitudinal Exact Boolean section retains a positive-volume manifold solid. Checked 1,296 per-marker frame states and minimum analytic clearance 0.10469 scene units; max native channel error 2.97e-8.
- Heat: 0.6 m tube, 8e-5 m²/s illustrative diffusivity, ends 20 C, initial center 100 C, center 41.4576 C after 600 s. Independent centered finite-difference PDE residual 1.20e-9 C/s; 36 temporal native shader scalar checks, max error 2.85e-8. Spatial solution implemented in the shader, not inferred from pixels. No CFD/FEA or empirically specified engineering part.
- Both scenes: 36 evaluated fixed assembly transforms each, no unresolved overlap candidates, projected frame margin 0.1682 (flow) and 0.1556 (heat). Header bounds pass. Scene checks are frame-sampled; do not certify mesh collisions or subframe paths.

## Denoising comparison
Matched existing v0.5 gear scene (frame 18), 480x270, raw 16-sample input, against noisy higher-sample 192-sample reference proxy. Display RGB unit range errors:

| Method | MAE | RMSE |
|---|---:|---:|
| Raw | 0.017098 | 0.029959 |
| OIDN LDR | 0.005761 | 0.013072 |
| OIDN HDR color/albedo/normal | 0.006803 | 0.014653 |

HDR reduced RMSE by approximately 51.1% relative to raw; LDR reduced it by 56.4%. This *single-frame* test does not establish temporal quality. HDR preserved input highlights above 1 (maximum 17.3984 before display transform); native albedo pass had some samples over 1 (0.061% components clipped for OIDN). See `evidence/v0.6/denoising_comparison.json`. Keep HDR as optional, existing defaults unchanged. This Blender build does not have native denoising compiled but exports the auxiliary passes.

## Native previews
Both clips: 480x270, 12 FPS, 36 native frames, 3 s each, 3 shots, 16/24/24 maximum Cycles samples, precision finish and external OIDN HDR guides. Both complete H.264 MP4 decode and frame-count/resolution/FPS validation passed. Actual end-to-end wall times 175.61 s (flow, 5 threads) and 174.28 s (heat, 4 threads) running concurrently; not calibrated single-job performance. Guide postprocessing total 8.151 s and 9.363 s respectively. Guide maxima 14.46 and 1.30 scene-linear units, largest clipped albedo fraction 1.0803% and 0%. See full QA receipts in evidence/v0.6.

Both clips are **review_required** (near-static final shot, frames 25–36); no black frames. Review of decoded frames from each shot found labels within the safe header, a visible longitudinal cutaway and moving cyan/gold markers, and a continuous temperature field that cools from warmer to blue-green colors. Remaining visible shortcomings: marker sizes/contrast are modest on low-resolution metallic surfaces; the duct has residual mottled reflections/noise; thermal clip is intentionally a simple false-color tube, lacking a richer spatial legend and dramatic camera/scene staging. Gradual model motion is real, but final-shot visual activity is insufficient for a final explainer. Avoid overstating denoising quality or cinematic realism. The previews are silent.

Production-length 1080p and 4K, temporal noise and full camera/lighting polish, CAD imports and physical solver integrations remain open. Stop before claiming final production readiness and obtain owner visual review and publication approval.
