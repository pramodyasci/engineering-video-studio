# CPU-first native 1080p workflow (v0.7)

## Create and run
    python -m engineering_studio templates create gear_train --profile cpu1080p --seconds 2 --material-rig steel --output outputs/fast.json
    python -m engineering_studio plan outputs/fast.json
    python -m engineering_studio run outputs/fast.json --output outputs/fast --threads 4 --chunk 12 --oidn /path/to/oidnDenoise --max-estimated-seconds 900 --render-timeout-seconds 1200

1920x1080, 24 FPS, 6/10/8 samples per three shots, adaptive thresholds .10/.08/.09, min samples 2, max bounces 4, diffuse 1, glossy/transmission 2, persistent render data, precision surface, existing OIDN RT LDR. AgX and existing high-resolution frame/QA pipeline are reused. External LDR is required by default because this Blender build lacks compiled native denoising. Opt-in profile: existing smoke/preview/high-quality 1080p/4K defaults unchanged. Persistent render data can increase RAM on complicated scenes. Use fewer threads or smaller scene if memory-bound; not measured on owner's PC.

Moderate lens settings (f/11, .12 frame shutter) on wide shots, disable both on the second technical detail shot for legibility. Scientific effects use neither blur nor depth of field. Use per-shot sharp_shots list, explicit supported lighting rigs (steel/aluminium/bronze/rubber/mixed) and standardized material-specific HDRI rotation/strength + native three softboxes. Existing CC0 HDRI is preserved. Material rig is a chosen presentation style, not measured light photometry. Existing 1080p and 4K profiles remain higher-sample alternatives. Low samples can destroy tiny details and cause shimmer; no guaranteed film quality.

Blender 4.3.2 native proof only. Check 4.0/4.1/4.2 with actual binaries before asserting cross-version compatibility. Reuse native persistent data, documented at https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/performance.html and sample control at https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/sampling.html.

## Queue
A manifest can live beside its relative JSON project paths:
    {"schema_version":1,"jobs":[{"id":"gear","project":"gear.json"},{"id":"screw","project":"screw.json"}]}

    python -m engineering_studio queue outputs/queue.json --output outputs/queue --threads 4 --chunk 12 --oidn /path/to/oidnDenoise --max-estimated-seconds 900 --render-timeout-seconds 1200

Runs sequentially, preserves each job directory and queue_state.json. On failure repeat exact manifest and settings; each job runs existing verified native frame cache and selected output cache. No shell interpolation, arbitrary executable manifest, or distributed scheduler. Identical manifest is required for same queue folder; detected project/source changes use a new directory. OIDN executable is forwarded only to jobs needing it. Raw and LDR result PNGs and per-frame receipt hashes are checked; changed raw or selected bytes regenerate the selected frame. Existing HDR dual receipts remain. Final encoded video gets full decode. Queue-wide completion is not human visual approval.

## Preliminary measurements
See V07_VALIDATION.md. 1080p 6-sample native render 8.49–9.13 s plus 1.53–1.69 s OIDN on cloud 8 threads; 10-sample total 15.31 s. The 32-sample matched baseline total 46.30 s. Actual new rig/optics three-frame excerpt 12.73–15.85 s including denoising. These timings do not predict the owner's fourth-generation i5 or entire film. Full 30-second production remains pending; CPU final rendering will still take hours. Keep inexpensive review sequences.
