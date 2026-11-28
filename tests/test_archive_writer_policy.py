"""Regression checks for workflow write serialization and development CI scope."""
from pathlib import Path
import re
import unittest

ROOT=Path(__file__).resolve().parents[1]

class ArchiveWriterPolicyTests(unittest.TestCase):
    def test_main_archive_writers_share_branch_scoped_non_canceling_queue(self):
        for name in ("courtside", "warehouse", "import"):
            content=(ROOT/".github/workflows"/(name+".yml")).read_text()
            block=re.search(r"(?m)^concurrency:\n((?:  [^\n]+\n)+)",content).group(1)
            self.assertIn("group: nba-main-archive-writer-${{ github.ref_name }}",block)
            self.assertIn("cancel-in-progress: false",block)
            self.assertIn("queue: max",block)
            self.assertIn("github.ref_name == github.event.repository.default_branch",content)

    def test_main_and_pr_validation_preserve_history_gate(self):
        content=(ROOT/".github/workflows/validate.yml").read_text()
        self.assertIn("push:\n    branches: [main]",content)
        self.assertIn("pull_request:\n    branches: [main]",content)
        self.assertIn("python -m unittest discover -s tests -v",content)
        self.assertIn("python scripts/history_guard.py",content)
        self.assertIn("github.event.pull_request.base.sha || github.event.before",content)
