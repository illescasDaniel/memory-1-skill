# Agent notes for this repository

This is the `memory-1` Agent Skill. The installable folder is `skills/memory-1`; `tests/` and `docs/` stay outside it.

## SKILL.md frontmatter

- It must parse as strict YAML. `npx skills` skips a skill whose frontmatter does not parse, and 1.5.1 shipped that way.
- In an unquoted value, never write `": "` or `" #"`, never end it with `:`, and never start it with `& * ! | > % @` or a backtick. Reword it, or wrap the whole value in double quotes.
- Keep to the agentskills.io fields (`name`, `description`, `license`, `metadata`); anything else goes under `metadata`. Keep the description under 1,024 characters and SKILL.md under the 20,000-character budget (`test_skill_md_fits_token_budget`).

## Before pushing a change under `skills/`

1. Bump `metadata.version` in `skills/memory-1/SKILL.md` (semver; it is the only place the version lives), or existing installs never get the change.
2. `python3 -m unittest discover -s tests`
3. `npx -y skills add . --list` must exit 0 and list `memory-1`, with no `SKILLS_SKILL_SKIPPED` line. Run it after every edit to the frontmatter.
4. If the change can move the SkillEvaluator score (SKILL.md size, description, structure), rerun it and update `docs/evaluation.md` and the README badge.
