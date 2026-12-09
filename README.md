<p align="center"><img src="assets/icon.svg" alt="memory-1 icon" width="96" height="96"></p>

# memory-1

<p align="center">
  <a href="https://github.com/illescasDaniel/memory-1-skill/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/illescasDaniel/memory-1-skill/actions/workflows/ci.yml/badge.svg"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue.svg"></a>
  <img alt="Python 3.9+" src="https://img.shields.io/badge/python-3.9%2B-3776AB.svg">
  <img alt="Standard library only" src="https://img.shields.io/badge/dependencies-none-brightgreen.svg">
  <a href="https://agentskills.io"><img alt="Agent Skill" src="https://img.shields.io/badge/Agent%20Skill-SKILL.md-8A2BE2.svg"></a>
</p>

Portable project memory for AI coding agents, stored as Markdown in your repository. Keep current status, decisions, preferences and their history in a form both people and agents can read. Optional session digests preserve additional detail.

- **Shared and reviewable:** files travel with the repository; no service required.
- **History with context:** new notes supersede old decisions instead of erasing them.
- **Clear trust rules:** code wins for current behavior; notes preserve the reasons and history.

## How it works

<img alt="memory-1 workflow: read project memory, capture decisions, log problems and workarounds in friction/, and update notes" src="assets/infographic.png" height="350">

At session start the agent reads the status and index. As work progresses it records decisions and preferences, logs anything that slowed it down (slow or flaky tests, broken commands, misleading docs), then updates the status before finishing.

| In `memory/` | Purpose |
| --- | --- |
| 📍 `NOW.md` | Current work, the last 3 outcomes and next steps; a short snapshot (40 lines / 3 KB), rewritten each time |
| 🗂️ `MEMORY.md` | Index of current notes and history |
| 📝 `notes/` | One dated fact or decision per file |
| 🧭 `topics/` | Optional topic pages for larger memories |
| 📌 `LATER.md` | Open items and follow-up suggestions |
| 🧱 `friction/` | One file per problem that slowed an agent down (slow or flaky tests, broken commands, misleading docs), with the workaround; a backlog to fix later |
| 🗄️ `sessions/` | Optional, local-only session digests; git-ignored |

<details>
<summary>See an example memory note</summary>

```markdown
---
name: secret-scan-per-line-requests
description: Secret scanner sends one candidate line per model request because batching hurt detection
type: decision
date: 2026-10-05
status: current
supersedes:
superseded_by:
source: 2026-10-05-1a2b3c4d.md
---

The secret scanner sends each candidate line to the local model in its own request.

**Why:** batching several lines dropped detection from 0.87 to 0.37; the extra cost is ~70 ms/line.
**Rejected:** batches of 8 lines.
**How to apply:** do not batch candidate lines when changing the scanner.
```

</details>

## Quick start

```bash
npx skills add illescasDaniel/memory-1-skill
```

Ask your agent **“set up memory-1”**. Add “with the session archive” if you want to export past sessions. Existing project memory is identified and a migration proposed; the old files stay until you confirm removal.

<details>
<summary>Manual installation and agent instructions</summary>

Copy the `skills/memory-1` folder into your agent's skills directory.

| | Project (shared with your team) | All your projects |
|---|---|---|
| Claude Code | `.claude/skills/memory-1/` | `~/.claude/skills/memory-1/` |
| Codex | `.agents/skills/memory-1/` | `~/.agents/skills/memory-1/` |
| Cursor | `.cursor/skills/memory-1/` | `~/.cursor/skills/memory-1/` |
| Others | add the `AGENTS.md` paragraph below | |

For agents that do not load skills, or to make the session-start read guaranteed, add this to `AGENTS.md` (or
`CLAUDE.md`):

```markdown
## Memory

Project memory lives in `memory/`. At session start read `memory/NOW.md` (check it against git) and `memory/MEMORY.md`. Code at HEAD wins for current behaviour;
notes win for why, history and preferences; a `superseded` note is history, not the current answer. For detail, open
the note's `source` session in `memory/sessions/` or grep there. Save decisions (with why), reversals (new note that
supersedes the old), preferences and incidents as one-fact notes. When a test, tool or documented command is very slow,
flaky, broken or misleading, grep `memory/friction/` for it and keep working after logging it: add a dated line to the
matching entry, or create `memory/friction/YYYY-MM-DD-<slug>.md` with frontmatter `date`, `area`, `severity` (slow,
flaky, broken, wrong-result, confusing, missing-feature or blocked) and `status: open`, then **Call**, **Expected**,
**Got** and **Workaround** lines. Before ending a session in which work happened,
rewrite `memory/NOW.md` from scratch (current work, the last 3 outcomes as one line each, next steps with the user's next step first, max 40 lines / 3 KB, no finished work or dated log). Full protocol: the `memory-1` skill.
```

Export sessions by hand (Python 3.9+, standard library only):

```bash
python3 path/to/skills/memory-1/scripts/export_sessions.py --project .
```

In a git worktree it collects the sessions of every worktree of the repository into the main checkout's
`memory/sessions` and links the worktree's `memory/sessions` to it when it can.

Check the memory folder (sizes, notes missing from the index, broken supersession links, malformed friction entries;
it also counts open friction entries); the skill runs it at the end of a session:

```bash
python3 path/to/skills/memory-1/scripts/memory_check.py --memory memory
```

> [!NOTE]
> Recommended with Claude Code: turn off its built-in auto memory for the project, so there is one memory and it is the
> one in the repository that every agent and teammate can read. Add `"autoMemoryEnabled": false` to
> `.claude/settings.json`. It is a recommendation, not a requirement: the two can coexist, but facts then end up in two
> places and only one of them is shared.

</details>

## Requirements and limits

Python 3.9+, standard library only. Transcript export is opt-in. It reads the local transcript stores of Claude Code,
Codex and opencode read-only, keeps only sessions from this project or its git worktrees, and writes to the git-ignored
`memory/sessions/`. Redaction is pattern-based: skim an export before sharing it. A missing source or a locked opencode
database is skipped with a note.

## Evaluation

[![NVIDIA SkillEvaluator quality A, 96.5 out of 100; keyless security scan low risk](assets/evaluation.svg)](docs/evaluation.md)

The keyless [NVIDIA SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) quality check gave **A, 96.5/100** on 1.5.1 (2026-12-09), after SKILL.md was cut under the checker’s 5,000-token estimate. The keyless SkillSpector scan reported **low risk (9/100) / caution**; its findings and limits are in the evaluation details. Tier 3 was attempted, but produced no valid live-agent result.

In a separate project benchmark, memory-1 scored **1.59/2**, close to searching raw session transcripts (**1.58/2**). This was one project and 30 questions, with the skill shaped on that project; it is not a general ranking. [Evaluation details](docs/evaluation.md) · [Benchmark method and results](docs/benchmark.md)

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The free, standard-library tests exercise the scripts using temporary fixtures. They require no API key and live outside the installable skill folder. They do not measure whether an agent follows the skill. See the [CI workflow](.github/workflows/ci.yml) for the test matrix. CI also runs `npx skills add . --list` to check that the skill still parses and installs.

## License

[MIT](LICENSE) · Issues and pull requests are welcome.
