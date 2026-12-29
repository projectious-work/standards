"""The layers of docs/layers.md; tools/layers.py finds the violations."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Layers(unittest.TestCase):
    def test_layers(self):
        done = subprocess.run([sys.executable, "tools/layers.py"], cwd=ROOT, text=True,
                              capture_output=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
