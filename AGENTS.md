# Master development guideline — reuse first

Applies to this repository and all future changes unless the project owner explicitly changes it.

**Do not build a capability from scratch before checking whether a reliable existing implementation can be reused.** The objective is premium engineering video quality, not maximizing original lines of code.

## Required workflow for every feature
1. Inspect this repository, its tests, prior phase resource packs and the upstream resource register. Avoid re-downloading an asset/repository that already exists.
2. Identify existing functionality in installed tools and relevant open-source projects. Check official documentation/source, supported versions, runtime and hardware cost, dependency requirements, license and asset rights. Do not treat downloaded source as installed or working.
3. Prefer (in order): existing in-repo module; tested native Blender/CAD/FFmpeg functionality; a compatible installed open-source dependency; an optional upstream adapter. Add a new dependency only if useful and justified. Do not copy restricted commercial assets or entire third-party repositories into Git.
4. Test a small proof of concept using the candidate. Preserve actual version and test result. For incompatible/unavailable candidates, document why and provide a fallback where practical.
5. Write only the missing glue code or feature that no suitable existing implementation supplies. Separate optional adapters from the core so the project remains usable under CPU-only and zero-extra-cost constraints.
6. Record the decision in docs/REUSE_REGISTER.md (feature, candidate, decision, reason, source, validation). Mark untested references honestly.
7. Integrate with the existing job schema, asset library and rendering workflow. Preserve backwards compatibility or document migrations; avoid parallel duplicate systems.
8. Run relevant unit/integration tests, render representative native frames, visually inspect actual results, record uncertainty and known flaws. Do not equate geometry topology with physical accuracy or file checks with visual quality.
9. Commit original changes and required attribution/metadata locally; publish to the GitHub repository only within the owner-approved scope and verify the remote commit. Keep third-party assets/large generated output separate where practical.

## Engineering and visuals
- Distinguish conceptual visual geometry from manufacturer-specific CAD; use verified dimensions and actual solver data for quantitative claims. No fabricated engineering accuracy or collision certification.
- Prefer deterministic native renders with realistic lighting, physically meaningful motion, temporal stability, clear cutaways and a clean camera. Use inexpensive previews before expensive production renders.
- Do not prioritize scripts, narration, music or publication before the owner approves visual quality.

## Shot direction (v0.4)
- Before planning a multi-shot film, consult the pinned project-local [shot-director](third_party/cinematic-skills/skills/shot-director/SKILL.md) and [EVS shot contract](docs/SHOT_DIRECTION.md). Use native Blender timelines and geometry checks rather than a second video engine.
- For optional geometry, see [the pinned Sculta runtime instructions](docs/SCULTA.md); preserve the original asset generator fallback and do not incorporate external executable code into the MIT distribution.

## Production gate (v0.5)
- Use the existing [production template factory and quality workflow](docs/PRODUCTION_TEMPLATES.md) before adding a new production subsystem. Prefer smoke / preview plans; budget high-resolution renders explicitly, and use native frame receipts, scene/config/tool fingerprints and scoped FFmpeg QA. Label illustrative models, do not bypass hard gates, and do not call automated file checks owner approval. Review source geometry, visibility, temporal stability and real GPU/CPU cost before publishing films.

## Scientific effects and visual fidelity (v0.6)
- Use [the documented analytic effects contract](docs/ENGINEERING_EFFECTS.md) for engineering quantities and scientific color. Distinguish field data from appearance, model time from screen time, and continuity/closed-form models from CFD/FEA. Keep labels derived from values; test units, conservation, boundaries and native frame evaluation.
- Compare denoising modes on matched scenes against a higher-sample proxy. HDR guides are optional, not a universal quality upgrade. Preserve raw bytes and selected-frame receipts, examine motion/occlusion and record clipping, sample counts and limits before claiming improvements.

## Owner master production requirements (v0.7 onward)
- Follow [13 mandatory requirements and release gates](docs/MASTER_PRODUCTION_REQUIREMENTS.md). Benchmark actual native CPU frames and include filtering time; preserve high-quality alternatives and technical readability. Do not imply that a cloud benchmark predicts the owner's i5.
- Exact CAD data remains BRep; render meshes are approximations. Validate units, orientation, contact and tolerances independently; do not certify nominal geometry or stress overlays.
- Keep job queue and frame receipts deterministic. Use real version-specific Blender test evidence for compatibility, and obtain owner publication approval per milestone.
