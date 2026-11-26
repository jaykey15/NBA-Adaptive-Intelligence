"""Exercise archive wrapper exit status without a network or actual Git writes."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
@unittest.skipUnless(shutil.which("bash"),"bash required")
class PartialCourtsideArchiveTests(unittest.TestCase):
    def run_wrapper(self,code,check=0,changed=False):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            git=root/"git"
            git.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$TEST_GIT_LOG"
case "$1" in
  diff) exit "$TEST_DIFF_CODE" ;;
esac
exit 0
""")
            python=root/"python"
            python.write_text("""#!/bin/sh
case "$1" in
  scripts/courtside.py) exit "$TEST_COURTSIDE_CODE" ;;
  scripts/nba.py) exit "$TEST_CHECK_CODE" ;;
esac
exit 0
""")
            for p in (git,python):p.chmod(0o755)
            log=root/"git.log"
            env=dict(os.environ,PATH=str(root)+os.pathsep+os.environ["PATH"],GITHUB_REF_NAME="main",GITHUB_RUN_ID="synthetic",TEST_GIT_LOG=str(log),TEST_COURTSIDE_CODE=str(code),TEST_CHECK_CODE=str(check),TEST_DIFF_CODE=str(int(changed)))
            result=subprocess.run(["bash",str(ROOT/"scripts/cloud_courtside.sh")],cwd=root,env=env,capture_output=True,text=True,timeout=10)
            return result,log.read_text()
    def test_partial_valid_archive_permits_dispatch(self):
        r,log=self.run_wrapper(2,changed=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn("Partial schedule coverage",r.stdout)
        self.assertIn("push -q origin",log)
    def test_partial_unchanged_archive_permits_dispatch(self):
        r,log=self.run_wrapper(2)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertIn("Partial schedule coverage",r.stdout)
        self.assertNotIn("push -q origin",log)
    def test_fatal_archive_failure_blocks_dispatch(self):
        r,log=self.run_wrapper(1,changed=True)
        self.assertNotEqual(r.returncode,0)
        self.assertNotIn("push -q origin",log)
    def test_partial_validation_failure_blocks_dispatch(self):
        r,log=self.run_wrapper(2,check=1,changed=True)
        self.assertNotEqual(r.returncode,0)
        self.assertNotIn("push -q origin",log)
