"""Production contract, native FFmpeg failure detection and cache receipt regression tests."""
import copy
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from engineering_studio.config import validate
from engineering_studio.templates import make_template,TEMPLATES,PROFILES
from engineering_studio.production import (estimate_budget,render_plan,sha_file,atomic_json,frame_receipt_valid,overlay_filter)
from engineering_studio.quality import evaluate_metrics,inspect_sequence,parse_metadata
class ProductionTests(unittest.TestCase):
    def test_all_profiles_and_templates(self):
        for name in TEMPLATES:
            for profile in PROFILES:
                c=make_template(name,profile)
                self.assertEqual(c["shots"][0]["start"],1)
                self.assertEqual(c["shots"][-1]["end"],c["frames"])
                self.assertEqual(sum(s["frames"] for s in estimate_budget(c)["shots"]),c["frames"])
                self.assertEqual(len(render_plan(c)),3)
                self.assertEqual(c["width"]*9,c["height"]*16)
                self.assertTrue(all("geometry_backend" not in n for n in c["components"]))
        self.assertTrue(any(n.get("geometry_backend")=="sculta" for n in make_template("gear_train",geometry="sculta")["components"]))
        with self.assertRaises(ValueError):make_template("screw_travel",geometry="sculta")
        with self.assertRaises(ValueError):make_template("gear_train",seconds=0)
    def test_reject_injection_and_invalid_plans(self):
        c=make_template("gear_train","smoke");k=c["shots"][0]["id"]
        for key,value in [("samples",True),("adaptive_threshold",float("nan")),("title","x':drawbox"),("detail","%{metadata:x}"),("motion_expected",1)]:
            d=copy.deepcopy(c);d["production"]["shots"][k][key]=value
            with self.assertRaises(ValueError):validate(d)
        d=copy.deepcopy(c);d["production"]["shots"].pop(k)
        with self.assertRaises(ValueError):validate(d)
        self.assertIn("between(n,0,3)",overlay_filter(c))
        self.assertGreater(estimate_budget(make_template("gear_train","1080p",30))["estimated_render_seconds"],estimate_budget(c)["estimated_render_seconds"])
    def test_cut_boundaries_and_static_flags(self):
        c=make_template("gear_train","smoke")
        rows=[{"YAVG":90.0,"YDIF":0.0} for _ in range(c["frames"])]
        for x in (4,8):rows[x]["YAVG"]=180;rows[x]["YDIF"]=80
        # Put the large luma change exclusively at a cut by keeping each shot level.
        for x in range(4,8):rows[x]["YAVG"]=180
        for x in range(8,12):rows[x]["YAVG"]=90
        q=evaluate_metrics(c,rows)
        self.assertEqual(q["status"],"review_required")
        self.assertFalse(any(x["kind"]=="large_mean_luma_change" for x in q["review_flags"]))
        self.assertTrue(any(x["kind"]=="near_static" for x in q["review_flags"]))
        rows[0]["pblack"]=99
        self.assertEqual(evaluate_metrics(c,rows)["status"],"fail")
        self.assertEqual(evaluate_metrics(c,rows)["black_frames"],[1])
        with self.assertRaises(ValueError):parse_metadata("frame:0 pts:0",1)
    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg unavailable")
    def test_real_ffmpeg_black_and_frame_receipt(self):
        c=make_template("gear_train","smoke")
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=480x270:r=6",
                            "-frames:v",str(c["frames"]),"-threads","1",str(p/"frame_%06d.png")],check=True)
            q=inspect_sequence(p,c)
            self.assertEqual(q["black_frames"],list(range(1,13)))
            self.assertEqual(q["status"],"fail")
            plan=render_plan(c);f=p/"frame_000001.png";row=plan[0]
            receipt={"fingerprint":"abc","frame":1,"shot":row["id"],"samples":row["samples"],
                     "adaptive_threshold":row["adaptive_threshold"],"actual_adaptive_threshold":row["adaptive_threshold"],
                     "sha256":sha_file(f),"seconds":1}
            atomic_json(f.with_suffix(".json"),receipt)
            self.assertTrue(frame_receipt_valid(p,c,1,plan,"abc"))
            self.assertFalse(frame_receipt_valid(p,c,1,plan,"other"))
            # Valid PNG bytes with different content must also invalidate the receipt.
            subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=c=red:s=480x270:r=6",
                            "-frames:v","1","-threads","1",str(f)],check=True)
            self.assertFalse(frame_receipt_valid(p,c,1,plan,"abc"))
    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg unavailable")
    def test_real_motion_analysis_and_overlay(self):
        c=make_template("gear_train","smoke")
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","testsrc2=size=480x270:rate=6","-frames:v","12",
                            "-threads","1",str(p/"frame_%06d.png")],check=True)
            q=inspect_sequence(p,c)
            self.assertFalse(q["black_frames"])
            self.assertEqual(q["status"],"review_required")
            subprocess.run(["ffmpeg","-v","error","-framerate","6","-i",str(p/"frame_%06d.png"),"-vf",overlay_filter(c),
                            "-frames:v","12","-c:v","libx264","-pix_fmt","yuv420p",str(p/"overlay.mp4")],check=True)
            from engineering_studio.qa import validate_video
            self.assertEqual(int(validate_video(p/"overlay.mp4",c)["nb_read_frames"]),12)
if __name__=="__main__":unittest.main()
