# Optional Sculta geometry
Sculta (formerly Forma) is a separate GPL-3.0-or-later executable, not part of the MIT codebase. Source: [Sculta 0.4.8 pinned revision](https://github.com/wrong-nebula/sculta/tree/f583f63fc70c6fd9e571703e776b871326f46931). The runtime is optional; do not bundle its binaries or automatically install/run arbitrary upstream scripts. This implementation uses Node 24 locally (upstream requires Node 18+), a controlled DSL, strict evaluation, a timeout, and a native Blender GLB import; no MCP server or other upstream commands are needed.

Obtain the official source snapshot at that revision over trusted HTTPS and extract it outside the Git-tracked tree. Keep LICENSE and corresponding source/terms available. In the project, `tools/sculta-v0.4.8/` should contain the original files named in `RUNTIME_BLOBS` in `engineering_studio/sculta.py`: LICENSE, package.json, bin/sculta.mjs, bin/blend-bridge.mjs, lib/index.mjs, lib/edge.mjs, wasm/sculta.wasm. Preserve paths, no global npm install needed. The adapter checks each Git blob digest and the CLI version before use. It fails closed if any pinned file is missing or changed. If an npm package layout differs, obtain this exact upstream revision instead. The original snapshot is not vendored. On Windows, use a compatible Node installation and explicit tool paths.

To run the optional hybrid scene from the project root:

    node tools/sculta-v0.4.8/bin/sculta.mjs --version
    python -m engineering_studio run projects/gearbox_directed_hybrid_preview.json --output outputs/hybrid_preview --threads 6 --sculta-runtime tools/sculta-v0.4.8 --oidn /path/to/oidnDenoise

The optional per-component `"geometry_backend": "sculta"` is implemented only for the original straight_pipe asset. Dimensions are expressed in scene units (converted to mm in the controlled DSL with metre-scale GLB exchange); assembly dimensions are illustrative, not manufacturer specifications. Strict diagnostics check dimensions, centered pivot, genus/holes, manifold, positive volume and all expected part names. The existing Blender asset bridge imports and welds the mesh, checks it again, and assigns the existing visual material; the assembly keeps the existing pivot, instancing, motion, section and QA. To use native geometry, remove this field, use a new output directory and omit --sculta-runtime. No silent fallback if the requested optional engine fails.

Matched geometry test:
    python -m pip install psutil
    python benchmarks/geometry_compare.py outputs/new_geometry_benchmark

It generates new local reports and GLBs, verifies diagnostics, and measures five cold and five warm trials of two matching polygonal bodies, including export. See [v0.4 evidence](V04_VALIDATION.md). This is not a general benchmark of CAD operations, rendering or video speed.
