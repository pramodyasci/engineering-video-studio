# Operating guide for a coding agent
Before every feature, follow the mandatory [reuse-first master guideline](../AGENTS.md) and update [the reuse register](REUSE_REGISTER.md).
1. Define the target machine, shot duration, resolution and engineering fidelity. Document source and units; if dimensions are unknown, label the model illustrative.
2. Prefer separate rigid meshes and named parent groups. Never modify geometry simply to conceal invalid movement.
3. Validate job JSON and test equations before opening Blender. Start with smoke test.
4. Build and save the source scene. Inspect camera and motion at endpoints and interior frames, especially exploded assembly clearance.
5. Light using a neutral studio rig first; use dramatic accents only if components stay readable. Preserve physical roughness, color and scale.
6. Render native frames. Compare denoising outputs, fine highlights and temporal stability. Keep caches and raw frames. No AI optical interpolation for mechanical movement.
7. Validate output dimensions, fps and decoded frame count; inspect visual render at target resolution. Do not equate machine QA with scientific accuracy.
8. Ensure all assets and references are licensed; keep large source packages external. Commit original source plus tests, documentation and manifests.
9. Run `python -m unittest discover -s tests -v`. Store job logs and QA reports outside tracked source, except deliberately selected verification records.
