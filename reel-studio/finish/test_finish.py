"""Run with python -m unittest from this directory."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from finish import compose, probe


class ReelTest(unittest.TestCase):
    def test_join(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            first, second, result = [root / f'{name}.mp4' for name in ('wide shot', 'vertical', 'out')]
            for path, size, sound in [(first, '640x360', False), (second, '360x640', True)]:
                inputs = ['-f', 'lavfi', '-i', 'sine=frequency=440'] if sound else []
                subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                                f'testsrc2=size={size}:rate=24', *inputs,
                                '-t', '1', '-c:v', 'libx264', str(path)], check=True)
            for fit in ('blur', 'crop'):
                out = result.with_name(f'{fit}.mp4')
                compose([first, second], out, 720, fit)
                video, audio = probe(out)
                self.assertTrue(audio)
                self.assertEqual((video['width'], video['height']), (720, 1280))
                self.assertAlmostEqual(float(video['duration']), 2, places=1)
                for pos, silent in [('0.2', True), ('1.2', False)]:
                    samples = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', pos,
                        '-i', str(out), '-t', '0.3', '-f', 's16le', '-'])
                    self.assertTrue(samples)
                    self.assertEqual(not any(samples), silent)
            with self.assertRaises(ValueError):
                compose([root / 'missing.mp4'], result, 720, 'blur')
