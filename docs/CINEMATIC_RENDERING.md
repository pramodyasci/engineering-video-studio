# v0.4 cinematic rendering
## Reused technology
Blender native Cycles, Principled BSDF, native F-curves and AgX, existing CC0 HDRI, official Intel Open Image Denoise (OIDN) 2.3.3 CPU RT filter, FFmpeg spatial NLMeans and existing native-frame render/QA pipeline. No artificial frame interpolation.

## Config
Schema 2 assembly jobs may contain a cinematic object: arc_degrees (camera orbit relative to existing position, -90 to +90), machined_finish (boolean), seed (integer), animated_seed (boolean), indirect_clamp (0 disables), motion_blur (0 disables; shutter fraction 0–1). When present, Cycles uses adaptive minimum samples, disables reflective/refractive caustics for this metal display scene, uses a matte plinth, and optionally adds subtle part-local roughness variation to existing metallic shaders. This is a deliberate studio approximation, not a measured material or general glass/liquid preset. The camera reuses existing eased native orbit and per-frame component framing check. Motion blur is optional and disabled in reviewed shots so mechanics remain crisp.

Denoise modes: oidn requires the standalone executable specified via --oidn, failing before rendering if absent; nlmeans invokes FFmpeg's spatial filter (s=4, p=7, r=11); native requires a compatible Blender build; external_optional allows optional OIDN; off disallows it. No temporal blending is applied; independent frame filtering may still flicker or soften detail. Fixed seed does not guarantee temporal stability.

| Project | Output | Frames | Samples | Denoise |
|---|---|---:|---:|---|
| gearbox_cinematic_preview.json | 480x270 12 FPS | 24 | 24 | NLMeans |
| gearbox_cinematic_1080p.json | 1920x1080 24 FPS | 96 | 192 | OIDN |
| gearbox_cinematic_4k.json | 3840x2160 24 FPS | 96 | 256 | OIDN |

## Installation
Run scripts/setup_oidn_linux.sh on Linux x86-64. Only the official binary archive is fetched, and only if not already present. The observed SHA-256 of the successfully tested archive is pinned for reproducibility, not an independently publisher-signed checksum. The binary and archive stay in ignored tools/; upstream Apache-2.0 license and third-party notices accompany the runtime. Windows users should obtain the matching official release and pass its oidnDenoise.exe path. See https://github.com/RenderKit/oidn/releases/tag/v2.3.3 and https://www.openimagedenoise.org/documentation.html. The prior Blender distro build lacks native OIDN, so our existing PNG-to-PFM adapter applies standalone display-referred LDR filtering. Native HDR + normal/albedo guides remain future work.

Example commands:

    bash scripts/setup_oidn_linux.sh
    python -m pip install ".[denoise]"
    python -m engineering_studio run projects/gearbox_cinematic_preview.json --output outputs/cinematic_preview
    python -m engineering_studio run projects/gearbox_cinematic_1080p.json --output outputs/cinematic_1080p --oidn tools/oidn/oidn-2.3.3.x86_64.linux/bin/oidnDenoise

## Review gates
Check actual frames and video, not merely the file header: sharp part edges, metal highlights, surface grain, camera framing, separation continuity, temporal shimmer and accurate source geometry. The previously reported AABB overlap candidate is disjoint on sampled hybrid frames by evaluated XY disk bounds; this is not certified mesh contact or a complete collision test. Production-length 1080p and 4K sequences are not yet benchmarked; time and RAM may be substantial, especially on CPU-only PCs. No scripts, narration, publishing or paid services are added.

For the three-shot hybrid proof and measured evidence, see [shot direction](SHOT_DIRECTION.md) and [v0.4 validation](V04_VALIDATION.md).
