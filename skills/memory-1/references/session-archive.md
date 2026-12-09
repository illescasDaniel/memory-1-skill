# Session archive

Read this before exporting sessions or answering from `memory/sessions/`.

The archive keeps the detail that notes summarise away. Export past sessions with the skill's script:

```bash
python3 <skill dir>/scripts/export_sessions.py --project .
```

It reads Claude Code (`~/.claude/projects/`), Codex (`~/.codex/sessions/`) and opencode (its SQLite database,
read-only) transcripts for this project, keeps only
user and assistant prose, redacts credential-like strings, and writes one file per session. It prints only the files
that are new or changed (a session that grew since the last export is rewritten), so it is safe to run every time.

After exporting, add one line per new session to `memory/sessions/INDEX.md` (and refresh the line of an updated one):
`- 2026-10-05 [2026-10-05-1a2b3c4d.md](2026-10-05-1a2b3c4d.md): secret scanner batching vs per-line requests; moved v0.3.0 tag`.

Transcripts are personal working history: the whole archive, `INDEX.md` included, stays on this machine, ignored by
`memory/.gitignore` (`/sessions`). To share a decision or a reason with the team, write a note in `memory/notes/`.
In a linked git worktree the archive lives in the main checkout: the exporter writes there, collects the sessions of
every worktree, and links `memory/sessions` to it when it can.

If `git ls-files memory/sessions` lists anything (an older setup committed it), run `git rm -r --cached memory/sessions`
and add the `/sessions` rule to `memory/.gitignore`; the old copies stay in git history.

## Arguments

`--project DIR`, `--out DIR`, `--since YYYY-MM-DD`, `--max-chars N`, `--claude-dir DIR` (repeatable), `--dry-run`.

## Limitations

- Transcript export is opt-in: run it only when the user wants an archive.
- It reads the local transcript stores of Claude Code, Codex and opencode, read-only, and keeps only sessions whose
  working directory is inside this project or one of its git worktrees. Other projects' sessions are not written.
- The output stays on this machine, in the git-ignored `memory/sessions/`.
- Redaction is pattern-based and can miss things: skim an export before sharing anything from it.
- If a source is missing, or opencode's database is locked or unreadable, the script skips it with a note on stderr.
  Re-run it later.

## Troubleshooting

| Error | Cause | Fix |
| --- | --- | --- |
| `no Claude Code, Codex or opencode sessions found` | No transcripts for this folder, or they live elsewhere | Run from the project root; pass `--claude-dir DIR` for a non-default Claude Code folder |
| `opencode: cannot open its database` | opencode is writing to it, or it is unreadable | Close opencode or wait, then re-run; the other sources are still exported |
| `could not link ...` | The filesystem does not allow symlinks (common on Windows) | Nothing to fix: sessions are in the main checkout's `memory/sessions/` |
