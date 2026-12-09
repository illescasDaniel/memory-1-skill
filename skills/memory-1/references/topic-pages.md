# Topic pages

Read this when `memory_check.py` says `MEMORY.md` passed 150 lines, or when one subject has about 8 or more notes.

When `MEMORY.md` passes 150 lines (the check says so), or one subject has about 8 or more notes, group notes by subject into
`memory/topics/<topic>.md`, one page per subject (a feature, component or area: `phone-picker`, `releases`). Notes stay
where they are; a page is a map and a synthesis, not a copy.

```markdown
# Help pages
Updated: 2026-11-20. Related: [installer](installer.md), [security](security.md)

## Now
Help pages render in a bundled Chromium (CEF) view ([help-view-cef](../notes/help-view-cef-backend.md)); JS bridge off
([help-js-bridge-off](../notes/help-js-bridge-off.md)).
## How it got here
- 2026-11-12 native system WebView chosen: Chromium added ~38 MB to the installer ([note](../notes/help-view-native-webview.md)).
- 2026-11-15 reversed to CEF: WebKitGTK on Ubuntu 20.04 broke the FAQ's CSS grid ([note](../notes/help-view-cef-backend.md)).
## Notes
- [Help view: bundled CEF](../notes/help-view-cef-backend.md) 2026-11-15: consistent rendering over installer size
- [Help pages: JS bridge off](../notes/help-js-bridge-off.md) 2026-11-12: security; no page-to-app calls
## History (superseded)
- [Help view: native WebView](../notes/help-view-native-webview.md) 2026-11-12 → superseded by help-view-cef-backend
```

- Do the switch in the session where the limit is passed, starting with the subjects that have the most notes; it
  does not have to cover every note at once.
- `MEMORY.md` then holds the trust line, one line per topic page (link, note count, what it covers), the newest ~20
  notes, and notes that fit no topic.
- Keep each page shorter than the notes it covers; it should abstract, not repeat. Every claim links its note.
- Keep superseded choices in "How it got here" and History: "what did we decide first" must stay answerable.
- One page per subject, edited by one session at a time; do not merge subjects into one long page.
