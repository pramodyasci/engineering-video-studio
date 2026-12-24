# Native engineering shot direction
Read the pinned MIT [shot-director](../third_party/cinematic-skills/skills/shot-director/SKILL.md), its foundations, time-and-space and review references before planning a sequence. We reuse its direction method instead of building a separate generative camera or video engine.

The optional schema-2 `shots` list uses native perspective cameras and timeline markers. It must cover frames 1 through the final frame contiguously, inclusive, with explicit `id`, `start`, `end`, `purpose`, `subject_action`, `reference`, `move`, `position`, `end_position`, `target`, `lens_mm` and required visible component IDs in `visible`. Lens and target are fixed per shot. Supported movements: hold (no camera movement), dolly (one sightline, eased translation), orbit (same radius/elevation, max 90 degrees; reuse the existing native orbit helper). A hold still allows component motion. No artificial frames. Shot cuts are native camera marker switches. Use zero legacy cinematic arc for a shot sequence.

Framing checks apply to the explicitly declared required components per shot so deliberate macro crops remain possible. Other components are still validated for motion; projected bounds don't guarantee they aren't occluded. Check actual stills, continuity, and teaching purpose before production. The three-shot hybrid gear preview shows the mechanism, closes in on the input bearing, then shows a stationary-angle staged separation. It is illustrative, not a certified gear design. Audio intentionally omitted pending owner's visual quality approval.

```bash
python -m engineering_studio run projects/gearbox_directed_hybrid_preview.json \
  --output outputs/hybrid_preview --threads 6 \
  --sculta-runtime tools/sculta-v0.4.8 --oidn /path/to/oidnDenoise
```
