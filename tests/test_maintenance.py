"""Guard the build and deploy workflow contract."""
import datetime
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]


class BuildWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.safe_load((ROOT / ".github/workflows/github_workflows_build.yml").read_text())
        cls.steps = cls.workflow["jobs"]["build"]["steps"]

    def test_deploys_built_site_through_pages_artifact(self):
        upload = next(step for step in self.steps
                      if step.get("uses", "").startswith("actions/upload-pages-artifact@"))
        self.assertEqual(upload["with"]["path"], "deploy")
        deploy = self.workflow["jobs"]["deploy"]
        self.assertEqual(deploy["needs"], "build")
        self.assertEqual(deploy["environment"]["name"], "github-pages")
        self.assertTrue(deploy["steps"][-1]["uses"].startswith("actions/deploy-pages@"))
        self.assertEqual(self.workflow["permissions"],
                         {"contents": "read", "pages": "write", "id-token": "write"})
        self.assertNotIn("gh-pages", str(self.workflow))

    def test_cache_date_is_utc_across_runner_timezones(self):
        step = next(step for step in self.steps if step.get("id") == "cache-date")
        for timezone in ("Pacific/Kiritimati", "Pacific/Honolulu"):
            with self.subTest(timezone=timezone), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / "output"
                subprocess.run(["bash", "-eu", "-c", step["run"]], check=True,
                               env=dict(os.environ, TZ=timezone, GITHUB_OUTPUT=str(output)))
                today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
                self.assertEqual(output.read_text(), f"date={today}\n")

    def test_cache_reuses_daily_keys_and_versioned_prefix(self):
        cache = next(step for step in self.steps if step.get("id") == "cache-winget")
        settings = cache["with"]
        self.assertIn("steps.cache-date.outputs.date", settings["key"])
        self.assertNotIn("github.run_id", settings["key"])
        prefix = settings["restore-keys"].strip()
        self.assertRegex(prefix, r"winget-pkgs-v\d+-")
        self.assertTrue(settings["key"].startswith(prefix))

    def test_all_cache_outcomes_refresh_upstream_default_branch_before_extraction(self):
        upstream = next(step for step in self.steps
                        if step.get("with", {}).get("repository") == "microsoft/winget-pkgs")
        cache = next(step for step in self.steps if step.get("id") == "cache-winget")
        extract = next(step for step in self.steps if "extract_packages.py" in step.get("run", ""))
        self.assertNotIn("if", upstream, "Misses, prefix restores and exact hits must all refresh")
        self.assertEqual(upstream["uses"], "actions/checkout@v7")
        self.assertNotIn("ref", upstream["with"], "Checkout must resolve the current upstream default")
        self.assertFalse(upstream["with"]["persist-credentials"])
        self.assertEqual(upstream["with"]["path"], cache["with"]["path"])
        self.assertLess(self.steps.index(cache), self.steps.index(upstream))
        self.assertLess(self.steps.index(upstream), self.steps.index(extract))
        self.assertNotIn("origin/master", str(self.steps))


if __name__ == "__main__":
    unittest.main()
