"""Sanity checks on the installable skill folder itself."""
import re
import unittest

from helpers import SKILL


class SkillPackageTests(unittest.TestCase):
    def test_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text()
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        fm = m.group(1)
        self.assertRegex(fm, r"(?m)^name: memory-1$")
        self.assertRegex(fm, r"(?m)^description: .{50,}")
        self.assertRegex(fm, r"(?m)^license: MIT$")

    def test_description_is_valid_plain_yaml(self):
        # a ": " inside an unquoted description made strict YAML parsers (npx skills) skip the skill in 1.5.1
        fm = re.match(r"---\n(.*?)\n---\n", (SKILL / "SKILL.md").read_text(), re.S).group(1)
        desc = re.search(r"(?m)^description: (.*)$", fm).group(1)
        if not desc.startswith(('"', "'")):
            self.assertNotIn(": ", desc)
            self.assertNotIn(" #", desc)

    def test_referenced_files_exist(self):
        text = (SKILL / "SKILL.md").read_text()
        for rel in set(re.findall(r"\b((?:scripts|templates|references)/[\w./-]+\.(?:py|md))", text)):
            with self.subTest(rel):
                self.assertTrue((SKILL / rel).exists(), rel)

    def test_skill_md_fits_token_budget(self):
        # SkillEvaluator deducts 15 efficiency points past 5,000 tokens (characters / 4); move detail to references/
        self.assertLessEqual(len((SKILL / "SKILL.md").read_text(encoding="utf-8")), 20000)

    def test_scripts_compile(self):
        for p in (SKILL / "scripts").glob("*.py"):
            compile(p.read_text(), str(p), "exec")

    def test_templates_present(self):
        for rel in ("NOW.md", "LATER.md", "MEMORY.md", ".gitignore", "sessions/INDEX.md", "notes/_example.md",
                    "friction/_example.md"):
            self.assertTrue((SKILL / "templates" / rel).exists(), rel)


if __name__ == "__main__":
    unittest.main()
