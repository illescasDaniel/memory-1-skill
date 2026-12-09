#!/usr/bin/env python3
"""Check a memory-1 folder and say what to fix (standard library only, Python 3.9+).

usage: memory_check.py [--memory DIR]      DIR defaults to ./memory
Prints one line per problem, each with the action to take; exits 1 if there is any.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

NOW_MAX, NEXT_MAX, DONE_MAX, INDEX_MAX, LATER_MAX, LATER_DAYS, LATER_LINE, SUGGEST_MAX = 40, 7, 3, 150, 40, 30, 240, 8
NOW_BYTES, NOW_LINE, DOING_MAX, LOG_DATES, DONE_LINE = 3000, 200, 12, 3, 160  # NOW.md byte budget, line width, Doing lines, dates that mean "log"
FRICTION_STATUS = re.compile(r"open|(fixed|wontfix) \((?![^)]*[<|])[^)]+\)")  # open, fixed (<ref>), wontfix (<why>)


def meta(path):
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8", errors="replace"), re.S)
    return dict(re.findall(r"(?m)^([\w-]+):[ \t]*(.*)$", m.group(1))) if m else None


def items(text, heading, top=False):
    m = re.search(rf"(?ms)^## {heading}[^\n]*\n(.*?)(?=^## |\Z)", text)
    pat = r"(?:[-*]|\d+[.)])\s" if top else r"\s*(?:[-*]|\d+[.)])\s"
    return [l for l in (m.group(1).splitlines() if m else []) if re.match(pat, l)]


def later_date(line):
    """The date a LATER.md line's age counts from: its newest "(kept YYYY-MM-DD)" marker, else its first date."""
    kept = re.findall(r"\(kept (\d{4}-\d{2}-\d{2})\)", line)
    d = max(kept) if kept else (re.search(r"\d{4}-\d{2}-\d{2}", line) or [None])[0]
    return datetime.date.fromisoformat(d) if d else None


def status_problems(label, text, rewrite_hint):
    """Size problems shared by NOW.md and memory/status/*.md: lines, bytes, line width, log-style dated entries."""
    out, lines = [], text.splitlines()
    size = len(text.encode("utf-8"))
    if len(lines) > NOW_MAX:
        out.append(f"{label} has {len(lines)} lines (limit {NOW_MAX}): {rewrite_hint}")
    if size > NOW_BYTES:
        out.append(f"{label} is {size} bytes (limit {NOW_BYTES}; it is read at every session start): {rewrite_hint}")
    wide = [l for l in lines if len(l) > NOW_LINE]
    if wide:
        out.append(f"{label} has {len(wide)} line(s) over {NOW_LINE} characters: one line says one thing; "
                   f"put the detail in a note and link it (first: {wide[0].strip()[:60]})")
    body = "\n".join(l for l in lines if not l.startswith("Updated:"))
    dates = set(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", body))
    if len(dates) >= LOG_DATES:
        out.append(f"{label} mentions {len(dates)} different dates: it reads like a log; keep only what is true now, "
                   f"drop dated history (git log and the notes keep it)")
    return out


def friction_problems(p):
    """Format problems in one memory/friction/ entry. Open entries are a backlog, not a problem."""
    m, label = meta(p), f"friction/{p.name}"
    if m is None:
        return [f"{label}: no frontmatter: add date, area, severity and status (see 'friction/')"], None
    out = []
    for k in ("date", "area", "severity", "status"):
        v = (m.get(k) or "").strip()
        if not v:
            out.append(f"{label}: {k} is empty: fill it in")
        elif k != "status" and ("|" in v or "<" in v):
            out.append(f"{label}: {k} is still the template text ({v[:40]}): pick one value")
    status = (m.get("status") or "").strip()
    if status and not FRICTION_STATUS.fullmatch(status):
        out.append(f"{label}: status '{status[:40]}' is not open, fixed (<commit, PR or branch>) or wontfix (<why>): "
                   f"set the one that applies")
    date = (m.get("date") or "").strip()
    named = re.match(r"\d{4}-\d{2}-\d{2}", p.name)
    if date and named is None:
        out.append(f"{label}: name it YYYY-MM-DD-<slug>.md with its date ({date}-...)")
    elif date and named is not None and named.group(0) != date:
        out.append(f"{label}: the file name date {named.group(0)} differs from date: {date}: make them match")
    return out, m


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--memory", default="memory")
    mem = Path(ap.parse_args().memory)
    if not mem.is_dir():
        sys.exit(f"no memory folder at {mem}")
    out = []
    now = mem / "NOW.md"
    if now.exists():
        text = now.read_text(encoding="utf-8", errors="replace")
        out += status_problems("NOW.md", text, "rewrite it from scratch for the current work: delete finished and other-workstream "
                               "status, move open items that are not next to LATER.md, move a parked workstream "
                               "to memory/status/<name>.md")
        doing = [l for l in (re.search(r"(?ms)^## Doing[^\n]*\n(.*?)(?=^## |\Z)", text) or [None, ""])[1].splitlines() if l.strip()]
        if len(doing) > DOING_MAX:
            out.append(f"NOW.md Doing has {len(doing)} lines (limit {DOING_MAX}): keep the current step only; "
                       f"the reasons go in a note, finished work is in git log")
        if len(items(text, "Next", True)) > NEXT_MAX:
            out.append(f"NOW.md Next has {len(items(text, 'Next'))} items (limit {NEXT_MAX}): keep the next steps, move the rest to LATER.md")
        if len(items(text, "Done recently", True)) > DONE_MAX:
            out.append(f"NOW.md Done recently has {len(items(text, 'Done recently', True))} items (limit {DONE_MAX}): delete the oldest; git log and the notes keep them")
        longdone = [l for l in items(text, "Done recently", True) if len(l) > DONE_LINE]
        if longdone:
            out.append(f"NOW.md Done recently has {len(longdone)} item(s) over {DONE_LINE} characters: one line per outcome "
                       f"(what, commit or note link, what it means for next); move the detail into a note "
                       f"(first: {longdone[0].strip()[:60]})")
        extra = [h for h in re.findall(r"(?m)^## (.+)$", text)
                 if not re.match(r"(Doing|Done recently|Next|Open questions)", h)]
        if extra:
            out.append(f"NOW.md has extra sections ({', '.join(extra)}): move their open items to LATER.md")
    else:
        out.append("NOW.md is missing: create it from the template")
    sdir = mem / "status"
    for sp in sorted(sdir.glob("*.md")) if sdir.is_dir() else []:
        out += status_problems(f"status/{sp.name}", sp.read_text(encoding="utf-8", errors="replace"),
                               "rewrite it from scratch; delete finished work")
    later = mem / "LATER.md"
    if later.exists():
        ltext = later.read_text(encoding="utf-8", errors="replace")
        rows = [l for l in ltext.splitlines() if re.match(r"\s*[-*]\s", l)]
        n = len(ltext.splitlines())
        sug = re.split(r"(?mi)^## Suggestions\s*$", ltext, maxsplit=1)
        srows = [l for l in (sug[1].split("\n## ")[0] if len(sug) > 1 else "").splitlines() if re.match(r"\s*[-*]\s", l)]
        if n > LATER_MAX:
            out.append(f"LATER.md has {n} lines (limit {LATER_MAX}; {len(srows)} suggestions, {len(rows) - len(srows)} other): "
                       f"delete done and overtaken lines, merge lines that ask for the same action, then delete "
                       f"suggestions down to the 3 that matter most; ask the user about (User) lines you cannot settle")
        if len(srows) > SUGGEST_MAX:
            out.append(f"LATER.md has {len(srows)} suggestions (limit {SUGGEST_MAX}): delete the ones whose cost of "
                       f"skipping is lowest")
        stray = [l for l in rows if "(Mine)" in l and l not in srows]
        if stray:
            out.append(f"LATER.md has {len(stray)} (Mine) line(s) outside '## Suggestions': move the ones that matter "
                       f"into that section (last in the file) and delete the rest")
        long = [l for l in rows if len(l) > LATER_LINE]
        if long:
            out.append(f"LATER.md has {len(long)} line(s) over {LATER_LINE} characters: say what to do and link the note, "
                       f"move the detail into the note, and split lines that join separate actions "
                       f"(first: {long[0].strip()[:80]})")
        ref = re.search(r"Updated:\s*(\d{4}-\d{2}-\d{2})", now.read_text(encoding="utf-8", errors="replace")) if now.exists() else None
        today = datetime.date.fromisoformat(ref.group(1)) if ref else datetime.date.today()
        old = [l for l in rows if "(User)" in l and (d := later_date(l)) and (today - d).days > LATER_DAYS]
        olds = [l for l in srows if (d := re.search(r"\d{4}-\d{2}-\d{2}", l))
                and (today - datetime.date.fromisoformat(d.group(0))).days > LATER_DAYS]
        if olds:
            out.append(f"LATER.md has {len(olds)} suggestion(s) older than {LATER_DAYS} days: raise each with the user "
                       f"once (or under Open questions in NOW.md if they are not there), then delete it unless accepted "
                       f"(first: {olds[0].strip()[:80]})")
        if old:
            out.append(f"LATER.md has {len(old)} (User) line(s) older than {LATER_DAYS} days: list them to the user and "
                       f"ask which to keep; add \"(kept YYYY-MM-DD)\" with today's date to each kept line, "
                       f"delete the rest (first: {old[0].strip()[:80]})")
        if rows and not re.search(r"(?m)^## ", ltext) and len(rows) > 10:
            out.append("LATER.md has no subject headings: group its lines under '## <subject>' and merge lines that ask for the same action")
    index = mem / "MEMORY.md"
    itext = index.read_text(encoding="utf-8", errors="replace") if index.exists() else ""
    topics = sorted((mem / "topics").glob("*.md")) if (mem / "topics").is_dir() else []
    ttext = "".join(t.read_text(encoding="utf-8", errors="replace") for t in topics)
    if len(itext.splitlines()) > INDEX_MAX:
        out.append(f"MEMORY.md has {len(itext.splitlines())} lines (limit {INDEX_MAX}): "
                   + ("move more note lines into their topic pages" if topics else
                      "create topic pages now (see 'Growing: topic pages'): group the notes by subject, one page each, "
                      "and replace their index lines with one line per page"))
    notes = sorted(p for p in (mem / "notes").glob("*.md") if not p.name.startswith("_")) if (mem / "notes").is_dir() else []
    names = {p.stem for p in notes}
    for p in notes:
        m = meta(p)
        if m is None:
            out.append(f"notes/{p.name}: no frontmatter: add it (see 'How to write a note')")
            continue
        if f"notes/{p.name}" not in itext and f"notes/{p.name}" not in ttext:
            out.append(f"notes/{p.name}: not listed in MEMORY.md or a topic page: add its line")
        if m.get("status") == "superseded" and not m.get("superseded_by"):
            out.append(f"notes/{p.name}: superseded but superseded_by is empty: name the note that replaced it")
        for k in ("supersedes", "superseded_by"):
            ref = (m.get(k) or "").strip().removesuffix(".md")
            if ref and ref not in names:
                out.append(f"notes/{p.name}: {k} {ref} is not a note: fix the slug")
        by = (m.get("superseded_by") or "").strip().removesuffix(".md")
        if by and m.get("status") != "superseded":
            out.append(f"notes/{p.name}: has superseded_by but status is {m.get('status')}: set status: superseded")
    for src, text, base in [(index.name, itext, mem)] + [(f"topics/{t.name}", t.read_text(encoding="utf-8", errors="replace"), t.parent) for t in topics]:
        for target in set(re.findall(r"\]\(([^)#\s]+\.md)\)", text)):
            if not re.match(r"[a-z]+:", target) and not (base / target).exists():
                out.append(f"{src}: link to {target} is broken: fix or remove the line")
    fdir = mem / "friction"
    entries = sorted(p for p in fdir.glob("*.md")
                     if not p.name.startswith("_") and p.name != "README.md") if fdir.is_dir() else []
    nopen = 0
    for p in entries:
        problems, m = friction_problems(p)
        out += problems
        nopen += bool(m and (m.get("status") or "").strip() == "open")
    for line in out:
        print("FIX", line)
    print(f"{len(notes)} notes, {len(topics)} topic pages, MEMORY.md {len(itext.splitlines())} lines, "
          f"NOW.md {len(now.read_text().splitlines()) if now.exists() else 0} lines/{len(now.read_bytes()) if now.exists() else 0} bytes, "
          f"LATER.md {len(later.read_text().splitlines()) if later.exists() else 0} lines, "
          f"{len(entries)} friction entries ({nopen} open), {len(out)} to fix")
    return 1 if out else 0


if __name__ == "__main__":
    sys.exit(main())
