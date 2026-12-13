"""Ensure the Node preload suppresses only the known jsdom canvas warning."""

import shutil
import subprocess
import unittest
from pathlib import Path


class NodeStderrFilterTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js is not installed")
    def test_only_the_known_canvas_warning_is_suppressed(self):
        filter_path = Path(__file__).resolve().parents[1] / "catwiz" / "node_stderr_filter.js"
        warning = "Not implemented: HTMLCanvasElement's getContext() method: without installing the canvas npm package"
        script = (
            "console.error(" + repr(warning) + ");"
            "console.error('unrelated diagnostic must remain visible');"
        )
        result = subprocess.run(
            ["node", "--require", str(filter_path), "-e", script],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertNotIn(warning, result.stderr)
        self.assertIn("unrelated diagnostic must remain visible", result.stderr)


if __name__ == "__main__":
    unittest.main()
