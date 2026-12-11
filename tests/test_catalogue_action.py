import json
from pathlib import Path
import tempfile
import unittest

from catalogue_action import generate


class CatalogueActionTests(unittest.TestCase):
    def test_independent_catalogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp)
            source = checkout / "custom manifests"
            for version in ("1.0", "2.0"):
                folder = source / "e" / "Example" / "Tool" / version
                folder.mkdir(parents=True)
                (folder / "Example.Tool.yaml").write_text(
                    f"PackageIdentifier: Example.Tool\nPackageVersion: '{version}'\n"
                    "ManifestType: singleton\nPackageName: Tool\n")
            generate(checkout, "custom manifests", "public", "owner/repo",
                     "https://owner.github.io/repo/")
            out = checkout / "public"
            catalog = json.loads((out / "packages.json").read_text())
            self.assertEqual(catalog["metadata"]["source"], "owner/repo")
            self.assertEqual(catalog["metadata"]["total"], 1)
            self.assertEqual(catalog["packages"][0]["version"], "2.0")
            self.assertEqual(catalog["packages"][0]["installCommand"],
                             "winget install --manifest '.\\custom manifests\\e\\Example\\Tool\\2.0'")
            html = (out / "index.html").read_text()
            self.assertIn("const LOCAL_MANIFESTS = true;", html)
            self.assertIn("https://github.com/owner/repo", html)
            self.assertNotIn("microsoft/winget-pkgs", html)
            for name in ("agent-access.html", "llms.txt"):
                self.assertIn("installCommand", (out / name).read_text())
                self.assertNotIn("winget install -e --id", (out / name).read_text())

    def test_empty_and_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            checkout = Path(tmp)
            (checkout / "manifests").mkdir()
            generate(checkout, "manifests", "public", "owner/repo",
                     "https://owner.github.io/repo/")
            self.assertEqual(json.loads((checkout / "public/packages.json").read_text())["packages"], [])
            for source, output in (("..", "other"), ("manifests", "manifests/out"),
                                   ("manifests", "public")):
                with self.subTest(source=source, output=output), self.assertRaises(ValueError):
                    generate(checkout, source, output, "owner/repo", "https://owner.github.io/repo/")
