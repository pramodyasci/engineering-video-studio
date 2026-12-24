import copy,shutil,subprocess,tempfile,unittest,json
from pathlib import Path
from engineering_studio.config import validate
from engineering_studio.templates import make_template
from engineering_studio.production import render_plan, atomic_json, sha_file, ldr_receipt_valid

class CPUProfileTests(unittest.TestCase):
    def test_profile_and_optical_settings(self):
        c=make_template('gear_train','cpu1080p')
        self.assertEqual((c['width'],c['height'],c['fps']),(1920,1080,24))
        self.assertEqual(c['denoise'],'oidn')
        self.assertEqual([x['samples'] for x in render_plan(c)],[6,10,8])
        self.assertEqual([x['adaptive_min_samples'] for x in render_plan(c)],[2,2,2])
        self.assertEqual(c['cinematic']['render_preset'],'cpu_fast')
        self.assertEqual(c['cinematic']['dof_fstop'],11)
        self.assertGreater(c['cinematic']['motion_blur'],0)
        self.assertEqual(make_template('gear_train','preview')['cinematic'].get('render_preset'),None)
        for name in ('venturi_flow','heat_diffusion'):
            x=make_template(name,'cpu1080p')
            self.assertEqual(x['cinematic']['motion_blur'],0)
            self.assertEqual(x['cinematic']['dof_fstop'],0)
    def test_optics_schema_and_light_rigs(self):
        for rig in ('steel','aluminium','bronze','rubber','mixed'):
            self.assertEqual(make_template('screw_travel',material_rig=rig)['cinematic']['material_rig'],rig)
        c=make_template('gear_train','cpu1080p')
        for k,v in (('material_rig','bad'),('dof_fstop',True),('dof_fstop',1),('render_preset','unknown')):
            x=copy.deepcopy(c);x['cinematic'][k]=v
            with self.assertRaises(ValueError):validate(x)
        c=make_template('venturi_flow','cpu1080p');c['cinematic']['motion_blur']=.2
        with self.assertRaises(ValueError):validate(c)
    @unittest.skipUnless(shutil.which('ffmpeg'),'FFmpeg unavailable')
    def test_selected_ldr_receipt(self):
        c=make_template('gear_train','smoke')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);raw=p/'raw.png';selected=p/'selected.png'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=c=gray:s=480x270','-frames:v','1','-threads','1',str(raw)],check=True)
            shutil.copyfile(raw,selected)
            r={'fingerprint':'f','raw_sha256':sha_file(raw),'selected_sha256':sha_file(selected),'seconds':.2,'filter':'OIDN RT LDR sRGB'}
            atomic_json(selected.with_suffix('.json'),r)
            self.assertTrue(ldr_receipt_valid(raw,selected,c,'f'))
            self.assertFalse(ldr_receipt_valid(raw,selected,c,'other'))
            raw.write_bytes(b'changed')
            self.assertFalse(ldr_receipt_valid(raw,selected,c,'f'))

class QueueTests(unittest.TestCase):
    def test_sequential_resume_and_manifest_guard(self):
        import argparse
        from engineering_studio.render_queue import run_queue,load_queue
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);job=p/'job.json';job.write_text(json.dumps(make_template('gear_train','smoke')))
            manifest=p/'queue.json'
            manifest.write_text(json.dumps({'schema_version':1,'jobs':[{'id':'a','project':'job.json'},{'id':'b','project':'job.json'}]}))
            args=argparse.Namespace(manifest=str(manifest),output=str(p/'out'),oidn='test')
            called=[]
            def fail_b(a):
                called.append(a.output)
                self.assertIsNone(a.oidn)
                if a.output.endswith('/b'):raise RuntimeError('interrupted')
            with self.assertRaises(RuntimeError):run_queue(args,fail_b)
            status=json.loads((p/'out'/'queue_state.json').read_text())['jobs']
            self.assertEqual(status['a']['status'],'verified')
            self.assertEqual(status['b']['status'],'failed')
            state=run_queue(args,lambda a:called.append(a.output))
            self.assertEqual(state['jobs']['b']['status'],'verified')
            self.assertEqual(len(called),4)
            manifest.write_text(manifest.read_text()+' ')
            with self.assertRaises(ValueError):run_queue(args,lambda a:None)
