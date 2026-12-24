# v0.6 — Visual fidelity and engineering effects

This version builds on the v0.5 production engine and its original 50-asset catalog. It adds two native analytical visualization templates, a precision material setting and optional scene-linear guided denoising. No new solver or external repository is required.

## Run a short preview

    python -m engineering_studio templates create venturi_flow --profile preview --seconds 3 --denoise hdr_oidn --output outputs/flow.json
    python -m engineering_studio plan outputs/flow.json
    python -m engineering_studio run outputs/flow.json --output outputs/flow --threads 4 --oidn /path/to/oidnDenoise --max-estimated-seconds 300 --render-timeout-seconds 420

Use heat_diffusion instead of venturi_flow for the thermal example. Omit --denoise hdr_oidn and --oidn for the installed FFmpeg preview fallback. The existing standalone display-referred OIDN mode (oidn) remains the HD/4K default; HDR-guided mode is experimental, not automatically better. No paid service is required. Render time estimates exclude HDR guide conversion/filtering; the worker timeout includes it in HDR mode.

## Model contract

Effects are optional on a fixed, native straight_pipe component in a schema-2 production job; one effect per job, maximum 3000 frames. No parent, joint motion, staged separation or Sculta geometry for effect components. Explicit scale: one scene unit = 0.1 m. Validation rejects incompatible dimensions, invalid numbers, unsupported combinations and too-large tracer time step. Every rendered frame is validated against native animation channels. Intermediate subframes are not validated (motion blur disabled in these templates); tracers recycle at inlet/outlet, not through the exterior.

### Mean-flow cutaway

The original straight_pipe adds optional throat_ratio (default 1, preserving the old pipe mesh). The laminar-looking stream markers are illustrative plug-flow trajectories, not a simulated fluid surface. Existing radius/mean_speed/FlowTravel functions determine the smooth constriction and travel-time table. For incompressible flow:

- A(x) = pi r(x)^2.
- U(x) = Q/A(x); Q = 1.6 L/s; nominal wide radius 0.0684 m and throat radius 0.0342 m.
- U(inlet) = 0.10886 m/s; U(throat) = 0.43543 m/s, 4 times the inlet speed. Q is conserved, time of passage approximately 4.17 s.
- The marker local radial fraction is conserved in the illustrative trajectory model. Color interpolates from cyan to gold with local mean speed. Sphere extent is bounded against the analytical bore; boundary fade is achieved by scaling, not removing the whole fluid.
- The native variable-bore mesh uses the existing 64-sided lathe, with a half-segment phase offset to avoid coplanar section degeneracies. Native Exact Boolean cutaway has a copper-colored section face. With finite mesh sampling, mathematical bore clearance is not independent geometry-intersection certification.

Not a Navier–Stokes solve: no pressure, viscosity, velocity profile, eddies, turbulence, cavitation or engineering-rated flow claim. This is a simple continuity illustration rather than a commercially specified Venturi meter. Camera-only colors are data, not physically emitting particles. Display supports are schematic.

### Axial thermal diffusion

Use a uniform-section hollow tube, length 0.6 m, homogeneous illustrative thermal diffusivity alpha = 8e-5 m²/s, constant 20 C ends, insulated sides. Initial sine mode with center 100 C. The exact 1D heat-equation solution is:

    T(x,t) = 20 + 80 sin(pi x / L) exp(-alpha (pi / L)^2 t)

The model clock is 0–600 s; it is compressed to the clip duration, not real-time motion. At 600 s the center is approximately 41.46 C. The native shader uses local generated axial coordinates, sine and keyframed decay factor. A camera-only false-color gradient is mapped over the *initial fixed* 20–100 C range; this is not incandescence or thermal camera radiometry. Exact PDE and boundary conditions are tested; no empirical conductivity selection, transient 3D heat transfer, convection, radiation or FEA. Numeric shot ranges are derived from the validated model, not invented labels.

## Surface finish and HDR guide passes

cinematic.surface_finish = precision adds radial tangent-based metal anisotropy and a restrained procedural bump to the existing machined-metal material. Classic is the backward-compatible default; the two effect templates select precision. Preserve real engineering dimensions, do not use noise displacement on precision geometry. A different finish is a visual choice, not measured surface roughness.

Select denoise = hdr_oidn for schema-2 production jobs. Requires Cycles denoising store passes, Blender Python numpy, the official external OIDN executable (tested 2.3.3). Native Blender exports scene-linear 32-bit EXR color, denoising albedo and normal. The adapter loads the guides via native Blender, uses the existing PFM transport, applies OIDN RT HDR with noisy auxiliaries and applies the scene's AgX view transform only after filtering. Albedo samples outside [0,1] are clipped and the fraction recorded; nonfinite input and materially invalid normals fail. Temporary EXRs/PFM files are per-worker, removed after success; large failed or high-resolution jobs can use significant disk/RAM. Raw and selected PNG hashes are both required to resume; no second LDR filter. A paired low-sample study found LDR OIDN lower error than HDR-guided OIDN against a 192-sample proxy, so select per scene after review. No guaranteed noise-free or flicker-free result.

## Review

Check model assumptions, numeric labels, camera framing, marker visibility and color, geometry, temporal stability and lighting before production. See [v0.6 local validation](V06_VALIDATION.md). Full production-length 1080p and 4K render gates remain outstanding.
