import contextlib
import io
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from helpers import SKILL, load

mc = load("memory_check")

NOTE = """---
name: {name}
description: d
type: decision
date: 2026-01-01
status: {status}
supersedes: {sup}
superseded_by: {by}
source:
---
body
"""


def run(mem):
    out = io.StringIO()
    argv = ["memory_check.py", "--memory", str(mem)]
    with mock.patch("sys.argv", argv), contextlib.redirect_stdout(out):
        code = mc.main()
    return code, out.getvalue()


class MemoryCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.mem = self.tmp / "memory"
        (self.mem / "notes").mkdir(parents=True)
        (self.mem / "NOW.md").write_text("# Now\nUpdated: 2026-01-01\n\n## Doing\n- x\n")
        (self.mem / "MEMORY.md").write_text("# Memory\n")

    def note(self, name, status="current", sup="", by="", indexed=True):
        (self.mem / "notes" / f"{name}.md").write_text(NOTE.format(name=name, status=status, sup=sup, by=by))
        if indexed:
            with (self.mem / "MEMORY.md").open("a") as f:
                f.write(f"- [{name}](notes/{name}.md) - d\n")

    def test_clean_memory_passes(self):
        self.note("a")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)
        self.assertIn("1 notes", out)
        self.assertIn("0 to fix", out)

    def test_missing_folder_exits(self):
        with mock.patch("sys.argv", ["x", "--memory", str(self.tmp / "nope")]):
            with self.assertRaises(SystemExit) as cm:
                mc.main()
        self.assertIn("no memory folder", str(cm.exception))

    def test_missing_now(self):
        (self.mem / "NOW.md").unlink()
        code, out = run(self.mem)
        self.assertEqual(code, 1)
        self.assertIn("NOW.md is missing", out)

    def test_now_too_long_and_extra_section(self):
        (self.mem / "NOW.md").write_text("# Now\n## Doing\n" + "- x\n" * 45 + "## Backlog\n")
        code, out = run(self.mem)
        self.assertEqual(code, 1)
        self.assertIn("lines (limit 40)", out)
        self.assertIn("extra sections (Backlog)", out)

    def test_now_byte_budget_catches_few_huge_lines(self):
        # 9 KB in under 15 lines passes a line limit; the byte and line-width limits must flag it
        (self.mem / "NOW.md").write_text("# Now\n## Doing\n" + ("word " * 400 + "\n") * 4)
        code, out = run(self.mem)
        self.assertEqual(code, 1)
        self.assertIn("bytes (limit 3000", out)
        self.assertIn("over 200 characters", out)

    def test_now_log_of_dates_and_long_done(self):
        (self.mem / "NOW.md").write_text("# Now\n## Doing\n- v3 (2026-12-01)\n- v4 (2026-12-04)\n- v5 (2026-12-05)\n"
                                         "## Done recently\n" + "".join(f"- d{i}\n" for i in range(4)))
        _, out = run(self.mem)
        self.assertIn("3 different dates", out)
        self.assertIn("Done recently has 4 items (limit 3)", out)

    def test_done_recently_items_must_be_one_short_line(self):
        (self.mem / "NOW.md").write_text("# Now\n## Done recently\n- Published 0.4.0 (1a2b3c4); nothing left.\n- " + "z" * 170 + "\n")
        _, out = run(self.mem)
        self.assertIn("1 item(s) over 160 characters", out)

    def test_now_doing_too_long_but_nested_next_ok(self):
        (self.mem / "NOW.md").write_text("# Now\n## Doing\n" + "x\n" * 13 + "## Next\n- a\n" + "  - sub\n" * 9)
        _, out = run(self.mem)
        self.assertIn("Doing has 13 lines", out)
        self.assertNotIn("Next has", out)

    def test_status_pages_are_checked(self):
        (self.mem / "status").mkdir()
        (self.mem / "status" / "video-a.md").write_text("# A\n" + "x\n" * 45)
        (self.mem / "status" / "ok.md").write_text("# B\nsmall\n")
        _, out = run(self.mem)
        self.assertIn("status/video-a.md has 46 lines", out)
        self.assertNotIn("status/ok.md", out)

    def test_template_now_passes(self):
        (self.mem / "NOW.md").write_text((SKILL / "templates" / "NOW.md").read_text())
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)

    def test_too_many_next_items(self):
        (self.mem / "NOW.md").write_text("# Now\n## Next\n" + "".join(f"- {i}\n" for i in range(8)))
        _, out = run(self.mem)
        self.assertIn("Next has 8 items", out)

    def test_unindexed_note(self):
        self.note("a", indexed=False)
        code, out = run(self.mem)
        self.assertEqual(code, 1)
        self.assertIn("not listed in MEMORY.md", out)

    def test_note_listed_in_topic_page_counts_as_indexed(self):
        self.note("a", indexed=False)
        (self.mem / "topics").mkdir()
        (self.mem / "topics" / "t.md").write_text("- [a](../notes/a.md)\n")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)

    def test_missing_frontmatter(self):
        (self.mem / "notes" / "bad.md").write_text("no frontmatter\n")
        _, out = run(self.mem)
        self.assertIn("no frontmatter", out)

    def test_underscore_notes_ignored(self):
        (self.mem / "notes" / "_example.md").write_text("junk")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)

    def test_supersession_problems(self):
        self.note("old", status="superseded", by="")           # superseded with no replacement
        self.note("new", sup="ghost")                           # points at a missing note
        self.note("mid", status="current", by="new")            # superseded_by but status current
        _, out = run(self.mem)
        self.assertIn("superseded_by is empty", out)
        self.assertIn("supersedes ghost is not a note", out)
        self.assertIn("set status: superseded", out)

    def test_valid_supersession(self):
        self.note("old", status="superseded", by="new")
        self.note("new", sup="old")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)

    def test_broken_index_link(self):
        with (self.mem / "MEMORY.md").open("a") as f:
            f.write("- [x](notes/missing.md)\n- [web](https://e.com/a.md)\n")
        _, out = run(self.mem)
        self.assertIn("link to notes/missing.md is broken", out)
        self.assertNotIn("e.com", out)

    def test_index_too_long(self):
        (self.mem / "MEMORY.md").write_text("# Memory\n" + "x\n" * 160)
        _, out = run(self.mem)
        self.assertIn("create topic pages", out)

    def test_later_checks(self):
        rows = "".join(f"- (Mine) 2026-01-01 s{i}\n" for i in range(9))
        (self.mem / "LATER.md").write_text(
            "# Later\n## Suggestions\n" + rows + "## Other\n- (User) 2025-01-01 old thing\n- (Mine) stray\n"
            + "- " + "y" * 250 + "\n")
        _, out = run(self.mem)
        self.assertIn("9 suggestions (limit 8)", out)
        self.assertIn("older than 30 days", out)
        self.assertIn("(User) line(s) older than", out)
        self.assertIn("(Mine) line(s) outside", out)
        self.assertIn("over 240 characters", out)

    def test_kept_marker_resets_user_line_age(self):
        (self.mem / "NOW.md").write_text("# Now\nUpdated: 2026-12-08\n\n## Doing\n- x\n")
        later = self.mem / "LATER.md"
        later.write_text("# Later\n## Releases\n- 2026-10-29 (User) Decide arm64. (kept 2026-11-20)\n")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)  # 18 days since kept, though 40 since first written
        later.write_text("# Later\n## Releases\n- 2026-10-29 (User) Decide arm64. (kept 2026-10-30) (kept 2026-11-01)\n")
        _, out = run(self.mem)
        self.assertIn("(User) line(s) older than", out)  # newest kept date is 37 days old
        later.write_text("# Later\n## Releases\n- 2026-10-29 (User) Decide arm64.\n")
        _, out = run(self.mem)
        self.assertIn("(kept YYYY-MM-DD)", out)
        self.assertEqual(mc.later_date("- 2026-10-29 x (kept 2026-11-20) (kept 2026-11-02)").isoformat(), "2026-11-20")
        self.assertIsNone(mc.later_date("- no date"))

    def friction(self, name, date="2026-12-01", severity="slow", status="open"):
        (self.mem / "friction").mkdir(exist_ok=True)
        (self.mem / "friction" / name).write_text(
            f"---\ndate: {date}\narea: tests\nseverity: {severity}\nstatus: {status}\n---\n\n**Call:** make test\n")

    def test_open_friction_is_a_backlog_not_a_problem(self):
        self.friction("2026-12-01-slow-tests.md")
        self.friction("2026-12-02-flaky-login.md", date="2026-12-02", severity="flaky", status="fixed (1a2b3c4)")
        self.friction("2026-12-03-old-docs.md", date="2026-12-03", severity="confusing", status="wontfix (docs are generated)")
        (self.mem / "friction" / "README.md").write_text("status: open | fixed (<commit>)\n")  # older setups keep one
        (self.mem / "friction" / "_example.md").write_text("junk")
        code, out = run(self.mem)
        self.assertEqual(code, 0, out)
        self.assertIn("3 friction entries (1 open)", out)

    def test_friction_format_problems(self):
        self.friction("2026-12-01-a.md", status="open | fixed (<commit or PR>) | wontfix (<why>)")
        self.friction("2026-12-01-b.md", severity="slow | flaky", status="fixed")
        self.friction("2026-11-30-c.md", status="done")
        self.friction("d.md")
        (self.mem / "friction" / "2026-12-01-e.md").write_text("no frontmatter\n")
        code, out = run(self.mem)
        self.assertEqual(code, 1)
        self.assertIn("friction/2026-12-01-a.md: status 'open | fixed", out)
        self.assertIn("friction/2026-12-01-b.md: severity is still the template text", out)
        self.assertIn("friction/2026-12-01-b.md: status 'fixed' is not", out)
        self.assertIn("friction/2026-11-30-c.md: status 'done' is not", out)
        self.assertIn("friction/2026-11-30-c.md: the file name date 2026-11-30 differs", out)
        self.assertIn("friction/d.md: name it YYYY-MM-DD-<slug>.md", out)
        self.assertIn("friction/2026-12-01-e.md: no frontmatter", out)

    def test_shipped_templates_pass(self):
        mem = self.tmp / "tpl"
        shutil.copytree(SKILL / "templates", mem)
        (mem / "notes" / "_example.md").unlink()  # the example is a template, not a note
        code, out = run(mem)
        self.assertEqual(code, 0, out)


class HelperTests(unittest.TestCase):
    def test_items(self):
        text = "## Next\n- a\n2. b\ntext\n## Done\n- c\n"
        self.assertEqual(mc.items(text, "Next"), ["- a", "2. b"])
        self.assertEqual(mc.items(text, "Nope"), [])

    def test_meta(self):
        p = Path(tempfile.mkdtemp()) / "n.md"
        p.write_text("---\nname: a\nstatus: current\n---\nbody")
        self.assertEqual(mc.meta(p), {"name": "a", "status": "current"})
        p.write_text("plain")
        self.assertIsNone(mc.meta(p))


if __name__ == "__main__":
    unittest.main()
