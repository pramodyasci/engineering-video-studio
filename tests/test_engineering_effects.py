"""Regression checks for explicitly scaled analytical effects and guided-frame receipts."""
import copy, math, shutil, subprocess, tempfile, unittest
from pathlib import Path
from engineering_studio.config import validate
from engineering_studio.templates import make_template, TEMPLATES
from engineering_studio.engineering_effects import flow_model, flow_analytics, particle_state, heat_analytics, heat_factor
from engineering_studio.effects_math import rod_temperature
from engineering_studio.asset_catalog import build, CATALOG
from engineering_studio.asset_mesh import validate_part
from engineering_studio.sculta import pipe_spec
from engineering_studio.production import overlay_filter, render_plan, sha_file, atomic_json, frame_receipt_valid

class EngineeringEffectsTests(unittest.TestCase):
    def test_flow_continuity_and_travel(self):
        n=make_template("venturi_flow")["components"][0]
        m=flow_model(n); q=flow_analytics(m)
        self.assertAlmostEqual(q["flow_lps"],1.6)
        self.assertAlmostEqual(q["speed_ratio"],4.,places=5)
        self.assertAlmostEqual(q["throat_m_s"],.435430,places=5)
        self.assertLess(q["max_flux_abs_error_scene3_s"],1e-10)
        self.assertLess(q["max_travel_relative_error"],.005)
        for f in range(48):
            for i in range(36):
                state=particle_state(m,i,36,4*f/47)
                self.assertGreaterEqual(state["clearance_scene_units"],0)
                self.assertGreaterEqual(state["scale"],0)
                self.assertLessEqual(state["scale"],1)
                self.assertTrue(all(0<=c<=1 for c in state["color"]))

    def test_heat_exact_boundaries_decay_and_pde(self):
        n=make_template("heat_diffusion")["components"][0]
        q=heat_analytics(n);self.assertAlmostEqual(q["length_m"],.6)
        self.assertAlmostEqual(q["start_peak_c"],100.)
        self.assertAlmostEqual(q["end_peak_c"],41.4576104331,places=8)
        self.assertLess(q["max_pde_residual_c_s"],1e-6)
        for t in (0,10,600):
            for x in (0,q["length_m"]):
                self.assertAlmostEqual(rod_temperature(x,t,q["length_m"],q["alpha_m2_s"],20,80),20.)
        self.assertGreater(heat_factor(n,10),heat_factor(n,600))

    def test_asset_reuse_and_topology(self):
        self.assertEqual(len(CATALOG),50)
        p=build("straight_pipe",diameter=1.8,length=6,throat_ratio=.5)[0]
        self.assertTrue(validate_part(p)["closed_manifold"])
        with self.assertRaises(ValueError):build("straight_pipe",throat_ratio=.1)
        with self.assertRaises(ValueError):pipe_spec({"diameter":1.8,"length":6,"throat_ratio":.5})
        self.assertEqual(build("straight_pipe"),build("straight_pipe",throat_ratio=1))

    def test_effect_schema_and_numeric_telemetry(self):
        c=make_template("venturi_flow","preview")
        self.assertIn("0.11-0.44 m/s (4.0x)",overlay_filter(c))
        for key,val in [("flow_lps",float("nan")),("particles",True),("clock_seconds",60)]:
            d=copy.deepcopy(c);d["components"][0]["effect"][key]=val
            with self.assertRaises(ValueError):validate(d)
        d=copy.deepcopy(c);d["components"][0]["effect"]["flow_lps"]=.8
        self.assertIn("Q 0.80 L/s",overlay_filter(validate(d)))
        d=copy.deepcopy(c);d["components"][0]["parameters"]["throat_ratio"]=1.
        with self.assertRaises(ValueError):validate(d)
        d=make_template("heat_diffusion")
        self.assertIn("Blue 20 C / orange 100 C",overlay_filter(d))
        self.assertIn("41 C",overlay_filter(d))
        d["components"][0]["effect"]["baseline_c"]=25
        self.assertIn("Blue 25 C / orange 105 C",overlay_filter(validate(d)))

    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg unavailable")
    def test_hdr_frame_receipt_validates_both_outputs(self):
        c=make_template("venturi_flow","smoke",denoise="hdr_oidn")
        plan=render_plan(c); row=plan[0]
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);raw=root/"frames";selected=root/"denoised_frames"
            raw.mkdir();selected.mkdir();f=raw/"frame_000001.png";d=selected/f.name
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=480x270","-frames:v","1","-threads","1",str(f)],check=True)
            shutil.copyfile(f,d)
            r={"fingerprint":"abc","frame":1,"shot":row["id"],"samples":row["samples"],"adaptive_threshold":row["adaptive_threshold"],
                "actual_adaptive_threshold":row["adaptive_threshold"],"seconds":1,"sha256":sha_file(f),
                "hdr_guide":{"filter":"OIDN RT HDR noisy guides","seconds":.5,"color_max":2.,"linear_output_max":2.,"albedo_out_of_range_fraction":.001,"selected_sha256":sha_file(d)}}
            atomic_json(f.with_suffix(".json"),r)
            self.assertTrue(frame_receipt_valid(raw,c,1,plan,"abc"))
            d.write_bytes(b"invalid")
            self.assertFalse(frame_receipt_valid(raw,c,1,plan,"abc"))

if __name__=="__main__":unittest.main()
