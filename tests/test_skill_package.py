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

    def test_frontmatter_values_are_safe_plain_yaml(self):
        # 1.5.1 shipped "description: ...session: a short ..."; strict YAML parsers (npx skills) skipped the skill
        fm = re.match(r"---\n(.*?)\n---\n", (SKILL / "SKILL.md").read_text(), re.S).group(1)
        for line in fm.splitlines():
            m = re.match(r"^ *(?:- )?[\w-]+: (.+)$", line)
            if not m or m.group(1)[0] in "\"'[{":  # quoted or flow values are left to the npx check in CI
                continue
            value = m.group(1)
            with self.subTest(line=line[:50]):
                self.assertNotIn(": ", value)
                self.assertNotIn(" #", value)
                self.assertNotIn("\t", value)
                self.assertFalse(value.endswith(":"))
                self.assertNotIn(value[0], "&*!|>%@`")

    def test_description_length(self):
        desc = re.search(r"(?m)^description: (.*)$", (SKILL / "SKILL.md").read_text()).group(1)
        self.assertLessEqual(len(desc), 1024)  # agentskills.io limit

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
