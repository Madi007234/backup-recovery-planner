"""Exercise exports through the public CLI."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "app.py"), *args],
            cwd=ROOT, text=True, encoding="utf-8", capture_output=True,
        )

    def test_sample_json_and_strict_exit(self):
        for flags in ([], ["--strict"]):
            result = self.run_cli("examples/sample.json", *flags)
            self.assertEqual(result.stderr, "")
            report = json.loads(result.stdout)
            self.assertGreater(len(report["rows"]), 0)
            self.assertEqual(result.returncode, 2 if flags and report["actionable"] else 0)

    def test_sample_exports(self):
        with TemporaryDirectory() as tmp:
            for fmt in ("html", "markdown", "csv"):
                with self.subTest(fmt=fmt):
                    target = Path(tmp) / f"report.{fmt}"
                    result = self.run_cli("examples/sample.json", "--format", fmt, "--output", str(target))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertTrue(target.read_text(encoding="utf-8").strip())

    def test_bad_json_is_controlled_failure(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{", encoding="utf-8")
            result = self.run_cli(str(path))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Input error", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
