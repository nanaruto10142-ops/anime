import json
from pathlib import Path
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import studio


class Tests(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(set(studio.sources.catalog()), set(studio.APPS) | set(studio.HOSTS))
        self.assertEqual(studio.quote('flow',10),30)
        self.assertEqual(studio.quote('adventure',31),120)
        self.assertEqual(studio.quote('directing',10),165)

    def test_generation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            args = SimpleNamespace(graph=root/'graph.json',node='1',text='rain',run_local=False,
                                   port=8188,out=root/'shots',fps=12)
            args.graph.write_text(json.dumps({'1':{'class_type':'CLIPTextEncode','inputs':{}},
                                              '2':{'class_type':'SaveImage','inputs':{}}}))
            with patch('studio.local') as local:
                studio.generate(args)
                local.assert_not_called()
                args.run_local = True
                local.return_value = b'{"CLIPTextEncode":{},"SaveImage":{"api_node":true}}'
                with self.assertRaises(ValueError):
                    studio.generate(args)
                self.assertFalse(args.out.exists())
                frame = subprocess.check_output(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=64x96',
                                                 '-frames:v','1','-c:v','png','-f','image2pipe','-'])
                result = {'ok':{'outputs':{'2':{'images':[{'type':'output','filename':'x.png'}]*2}}}}
                local.side_effect = [b'{"CLIPTextEncode":{},"SaveImage":{}}',b'{"prompt_id":"ok"}',
                                     json.dumps(result).encode(),frame,frame]
                studio.generate(args)
                self.assertTrue((args.out/'shot.mp4').stat().st_size)
                self.assertEqual(local.call_args_list[2].args[2]['prompt']['1']['inputs']['text'],'rain')
