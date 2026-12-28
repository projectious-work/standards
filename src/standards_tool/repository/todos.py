# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""TODO and FIXME markers without a ticket."""
import re

from ..foundation import git, inside

# A marker is a TODO or FIXME followed by ":" or "("; prose mentions do not count.
MARKER = re.compile(r"\b(TO" r"DO|FIX" r"ME)\b(?=\s*[:(])(\s*\(([^)\n]*)\))?")

# A ticket is #123, a key such as PROJ-123 (two or more letters first, not a
# standard or encoding name such as UTF-8 or ISO-27001), or a URL.
TICKET = re.compile(r"#[0-9]+|\b([A-Z]{2,}[A-Z0-9]*)-[0-9]+\b|[a-z]+://\S")

NOT_TICKET = {"ASCII", "ECMA", "IEC", "IEEE", "ISO", "MD", "RFC",
              "SHA", "TLS", "UCS", "UTF", "WCAG"}

TODO_LIMIT = 20
TODO_MAX_BYTES = 1_000_000


def has_ticket(text):
    """True when the marker text names a ticket (ARC-034); see TICKET."""
    return any(not (m.group(1) and m.group(1) in NOT_TICKET)
               for m in TICKET.finditer(text))


def tracked_text_files(repo, exclude):
    """Repository files Git tracks or would track, minus excluded prefixes."""
    out = git(repo, "ls-files", "-z", "--cached", "--others",
              "--exclude-standard", strip=False)
    if out is None:
        return []
    return sorted(f for f in set(out.split("\0")) if f
                  and not any(f == e or f.startswith(e + "/") for e in exclude)
                  and (repo / f).is_file() and not (repo / f).is_symlink()
                  and inside(repo, repo / f))


def check_todos(repo, exclude, warnings):
    """Markers without a ticket (ARC-034): the first TODO_LIMIT in detail,
    then a count. Files over TODO_MAX_BYTES or not UTF-8 are skipped."""
    found = 0
    for name in tracked_text_files(repo, exclude):
        path = repo / name
        try:
            if path.stat().st_size > TODO_MAX_BYTES:
                continue
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        line, pos = 1, 0
        for m in MARKER.finditer(text):
            if m.group(3) and has_ticket(m.group(3)):
                continue
            found += 1
            if found > TODO_LIMIT:
                continue
            line += text.count("\n", pos, m.start())
            pos = m.start()
            warnings.append(f"{name}:{line}: {m.group(1)} without a ticket; "
                            f"fix: write {m.group(1)}(#123): ... (ARC-034)")
    if found > TODO_LIMIT:
        warnings.append(f"... and {found - TODO_LIMIT} more "
                        f"{'TO' 'DO'}/{'FIX' 'ME'} markers without a ticket")
