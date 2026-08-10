#!/usr/bin/env python3
"""Regression tests for the Arabic narration alignment audit CLI."""

import subprocess
import tempfile
import unittest
from pathlib import Path


AUDIT = Path(__file__).with_name("audit-arabic-narration-alignment.py")


SOURCE = """\
# coarse_entry
EN: {1.1|You feel very cold.}
AR: {1.1|بْتِحِسّْ} {1.1|بْبَرْدْ} {1.1|كَتِيرْ.}
LA: {1.1|btiḥiss} {1.1|b-bard} {1.1|ktīr.}

# fine_entry
EN: {1.1|You feel} {1.2|very} {1.3|cold.}
AR: {1.1|بْتِحِسّْ} {1.3|بْبَرْدْ} {1.2|كَتِيرْ.}
LA: {1.1|btiḥiss} {1.3|b-bard} {1.2|ktīr.}
"""


class AuditCliTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.source = Path(self.temp.name)
        self.align = self.source / "sample.align"
        self.align.write_text(SOURCE, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_audit(self, *arguments):
        return subprocess.run(
            ["python3", str(AUDIT), "--source", str(self.source), *arguments],
            check=False,
            text=True,
            capture_output=True,
        )

    def test_file_accepts_full_path(self):
        result = self.run_audit("--file", str(self.align), "--coarse")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("coarse_entry coarse", result.stdout)

    def test_unknown_file_is_an_error(self):
        result = self.run_audit("--file", "missing.align")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no narration source named missing.align", result.stdout)

    def test_empty_existing_file_is_clean(self):
        empty = self.source / "empty.align"
        empty.write_text("// Deliberately empty scope.\n", encoding="utf-8")
        result = self.run_audit("--file", str(empty), "--coarse")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Review candidates: 0", result.stdout)

    def test_coarse_mode_distinguishes_fine_ids(self):
        result = self.run_audit("--file", "sample.align", "--coarse")
        self.assertIn("sample.align:coarse_entry coarse", result.stdout)
        self.assertNotIn("sample.align:fine_entry coarse", result.stdout)

    def test_entry_range(self):
        result = self.run_audit(
            "--file", "sample.align", "--id-from", "fine_entry",
            "--id-to", "fine_entry", "--coarse",
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("coarse_entry", result.stdout)


if __name__ == "__main__":
    unittest.main()
