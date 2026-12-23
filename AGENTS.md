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
9. Commit original changes and required attribution/metadata to the private Git repository; verify the remote commit. Keep third-party assets/large generated output separate where practical.

## Engineering and visuals
- Distinguish conceptual visual geometry from manufacturer-specific CAD; use verified dimensions and actual solver data for quantitative claims. No fabricated engineering accuracy or collision certification.
- Prefer deterministic native renders with realistic lighting, physically meaningful motion, temporal stability, clear cutaways and a clean camera. Use inexpensive previews before expensive production renders.
- Do not prioritize scripts, narration, music or publication before the owner approves visual quality.
