# v0.5 validation evidence — 2026-12-24

Status: **initial production-template factory and automated quality workflow verified locally; human production quality gate still open**. Blender 4.3.2 CPU; FFmpeg 7.1.6; optional Sculta WASM 0.4.8 + OIDN 2.3.3. Existing pinned MIT shot guide, original 50-asset catalog, CC0 HDRI and native renderer reused. No paid services or new repository downloads.

## Tested native outputs

All four jobs passed encoded full decode, frame count, FPS and dimensions. All have production status review_required and approval pending; none should be called a final film.

| Job | Native frames | FPS | Native sec | End-to-end sec | Transform checks | Header safe gap | Review flags |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Gear smoke](evidence/v0.5/gear_smoke_qa.json) | 12 | 6 | 20.188 | 26.71 | 84 | 0.02761 | 0 |
| [Screw smoke](evidence/v0.5/screw_smoke_qa.json) | 12 | 6 | 22.366 | 26.27 | 36 | 0.04419 | 0 |
| [Rotor/stator smoke](evidence/v0.5/rotor_smoke_qa.json) | 12 | 6 | 35.667 | 40.53 | 48 | 0.10314 | 0 |
| [Gear hybrid preview](evidence/v0.5/gear_hybrid_preview_qa.json) | 36 | 12 | 109.438 | 120.46 | 252 | 0.02761 | 0 |

Total unique successful native frames 72, sampled component-transform checks 420, nine seconds of footage across four independent jobs at 480×270. Gear/screw/rotor smokes use 6/8/10 samples by shot without denoise; 3-second gear hybrid preview uses actual pinned Sculta sleeve, 16/24/24 Cycles samples with respective .045/.035/.035 adaptive thresholds and OIDN. Native GLB check again found 256 welded vertices, manifold, genus 1, positive volume 0.7055134956792565 scene units cubed, original scale and steel material. No unapproved AABB candidates, black frames or temporal review flags in these jobs. All reported margins concern declared subjects; no claim of visibility or collision certification. Some jobs overlapped on shared cloud CPU; render times are observations, not controlled performance comparisons or user-PC estimates.

Hybrid render budget estimate was 73.95 s; actual native time 109.438 s (~48% above estimate), before denoise/encode. The smoke estimates were 18s each and also underestimated observed costs. This validates the need to expose estimates and separate actual hard timeout. Do not rely on the numerical estimate as a hard deadline.

## Failure and resume proof

- All 33 unit tests passed after the final worker fix, including actual Sculta exports, native FFmpeg motion/black-frame fixtures, annotation encoding, schema rejection and valid-but-modified PNG receipt rejection. Old v0.4 28 tests retained.
- Initial preflight rejected obstructed header zones for screw and rotor shots. Wide/retargeted cameras passed. Initial worker omitted measured adaptive threshold in the cache receipt; the raw sequence gate properly rejected the footage. Worker fixed and all jobs rerendered with complete receipts. No receipt fabricated or gate bypassed.
- A one-second estimate cap rejected an 18s smoke plan before creating its job output directory. Deliberate 0.1s native worker timeout exited nonzero without producing a video.
- Added a newline to a copy of the cached scene-validation file in the test output; invocation refused the mismatched hash. Restored the exact original JSON.
- Replaced frame 1 with another valid PNG from the same test job without editing its receipt. Next run rerendered one frame, retained 11, completed in 6.11s; [repair report](evidence/v0.5/cache_repair_qa.json). Then [full resume](evidence/v0.5/cache_resume_qa.json) retained all 12, completed in 0.72s, and reproduced the initial encoded video SHA-256. Times are single observations on shared compute.
- Remote CI is defined, not executed; native tests ran locally and optional headless workflow requires owner-provisioned isolated runner.

## Visual observations

Actual decoded representative frames from all nine smoke shots and the three hybrid shots were inspected. The fixed annotation header/text remained legible and cut-specific, orange section faces and staged movement aid explanation. In the denoised preview the middle shot now explains gear mesh instead of the formerly obstructed bearing close-up, and the final lift reveals the bearing. Smoke previews have deliberately obvious sampling noise and low 6 FPS; rotor/stator cutaway and screw-thread contact are illustrative; some close details are small. The hybrid render is visibly smoother but retains softened metallic reflections, approximate tooth shapes and only 12 FPS. No narration, original music or further effects requested or added. High sample HD guide-pass denoise, full temporal review and owner approval remain necessary.

The combined smoke reel is a direct concatenation of the three decoded 2s clips at 6 FPS (36 frames, 6s, H.264 480×270); full decode passed, SHA-256 30f3fb7809e1c2ea4eed41aa37b97a0ee16fd826e79bd84e845115f30c6377ac. The separate Sculta/OIDN 3s preview SHA-256 dbb41b99c685206338e14cf85ee98d62ec64fac037a165711b1011268ea86100. Media remain outside Git.

Reproduce from PRODUCTION_TEMPLATES.md: smoke for each of gear_train, screw_travel and rotor_stator; hybrid gear_train with --profile preview --seconds 3 --geometry sculta --denoise oidn followed by run with the official pinned runtime and OIDN executable. Local QA JSON reports are retained in docs/evidence/v0.5; generated scene/video binaries remain outside Git.
