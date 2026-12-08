"""Self-tests for api-bounty-hunter-skill (stdlib unittest)."""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class KitTests(unittest.TestCase):
    def test_skill_has_method_steps(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for step in (
            "Step 0",
            "Step 1",
            "Step 2",
            "Step 3",
            "Step 4",
            "Step 5",
            "Step 6",
        ):
            self.assertIn(step, text)

    def test_every_pattern_has_required_sections(self):
        for path in sorted((ROOT / "patterns").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for section in (
                "## Root cause",
                "## Detection",
                "## PoC sketch",
                "## Fix",
                "## Audit checklist",
            ):
                self.assertIn(section, text, f"{path.name} missing {section}")

    def test_five_patterns_present(self):
        patterns = sorted((ROOT / "patterns").glob("*.md"))
        self.assertEqual(len(patterns), 5)

    def test_readme_lists_patterns(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in (
            "Broken access control",
            "Authentication bypass",
            "Server-side request forgery",
            "Business logic",
            "rate limiting",
        ):
            self.assertIn(name, text)

    def test_checklist_and_templates_exist(self):
        self.assertTrue((ROOT / "checklists" / "API-AUDIT-CHECKLIST.md").exists())
        self.assertTrue((ROOT / "templates" / "ENDPOINT-MAP.md").exists())
        self.assertTrue((ROOT / "templates" / "REPORT-TEMPLATE.md").exists())

    def test_no_personal_info_markers(self):
        for path in ROOT.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("xyzcryp0", text, str(path))
            self.assertNotIn("rjrajput-web3", text, str(path))


if __name__ == "__main__":
    unittest.main()
