# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command adherence."""
import datetime, re

from ..bundle import require_manifest
from ..checks import skipped_checks
from ..foundation import finding_exit, git_exact, parse_options, shown, usage_error
from ..repository import settings_data
from .records import Tally

MAX_CHANGES = 5000
NAMES_IN_LINE = 5
TEXT_COLUMNS = ("why missed", "until")


def full_commit(repo, ref):
    """The commit ID of a name of this clone; exit 1 when it names none."""
    out = git_exact(repo, "rev-parse", "--verify", "--quiet", "--end-of-options",
                    f"{ref}^{{commit}}")[0]
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", (out or "").strip()):
        finding_exit([f"adherence: {shown(ref)} names no commit here; fix: fetch it or "
                      "correct the name"])
    return out.strip()


def messages(repo, since):
    """([(commit, message)] of the newest changes, whether older ones were left out)."""
    head = full_commit(repo, "HEAD")
    without = [f"^{full_commit(repo, since)}"] if since is not None else []
    out = git_exact(repo, "log", "-z", "--first-parent", "--no-show-signature", "--no-notes",
                    "--no-color", "--encoding=UTF-8", "--format=tformat:%H%n%B",
                    f"--max-count={MAX_CHANGES + 1}", head, *without, "--")[0]
    if out is None:
        finding_exit(["adherence: git cannot read the history; fix: run git fsck"])
    found = [tuple(entry.split("\n", 1)) for entry in out.split("\0") if entry]
    return found[:MAX_CHANGES], len(found) > MAX_CHANGES


def counted(number, one, many):
    return f"{number} {one if number == 1 else many}"


def exceptions(data, today):
    """[(rule, 'last day, days left')] of standards.toml."""
    rows = []
    entries = data.get("repository", {}).get("exceptions", [])
    for rule, last in sorted((e["rule"], e["expires"]) for e in entries):
        left = (datetime.date.fromisoformat(last) - today).days
        rows.append((rule, f"{last}, " + ("expired" if left < 0 else
                                          counted(left, "day left", "days left"))))
    return rows


def aligned(width, heading, rows):
    """Lines with aligned columns: names and texts to the left, numbers to the right."""
    lines = []
    for name, *cells in (heading, *rows):
        cells = [str(cell) if title in TEXT_COLUMNS else f"{cell:>{len(title)}}"
                 for title, cell in zip(heading[1:], cells)]
        lines.append((f"{name:<{width}}" + "  ".join(cells)).rstrip())
    return lines


def unnamed(skills):
    """Lines with the skills that no change names."""
    if not skills:
        return []
    rows = [", ".join(skills[i:i + NAMES_IN_LINE])
            for i in range(0, len(skills), NAMES_IN_LINE)]
    return [counted(len(skills), "skill is", "skills are") + " named in no change:",
            *(",\n".join(f"  {row}" for row in rows).split("\n"))]


def report_parts(tally, bundle_skills, excepted, since, older, shallow):
    """The parts of the report, each a list of lines."""
    named, broken, skipped = tally.skills(), tally.broken(), sorted(tally.skipped.items())
    width = 2 + max(map(len, ["exception", *named, *(r[0] for r in broken),
                              *(r[0] for r in skipped), *(r[0] for r in excepted)]))
    yield [f"adherence: {counted(tally.changes, 'change', 'changes')}"
           + (f" since {shown(since)}" if since is not None else "")
           + f", {tally.recorded} with records"]
    if older:
        yield [f"older changes were left out: only the newest {MAX_CHANGES:,} are read"]
    if shallow:
        yield ["this clone is shallow: older changes are missing"]
    if named:
        yield aligned(width, ("skill", "used", "missed", "why missed"),
                    [(s, tally.used[s], tally.missed[s], tally.why(s)) for s in named]) \
            + unnamed(sorted(set(bundle_skills) - set(named)))
    if broken:
        yield aligned(width, ("rule", "check", "review", "later"), broken)
    if skipped:
        yield aligned(width, ("check", "skipped"), skipped)
    if excepted:
        yield aligned(width, ("exception", "until"), excepted)
    if tally.unreadable:
        places = ", ".join(f"{c[:12]} line {n}" for c, n in tally.unreadable[:3])
        yield [counted(len(tally.unreadable), "line is", "lines are")
               + f" not readable: {places}"]
    yield [counted(tally.changes - tally.recorded, "change has", "changes have")
           + " no records. A skill or rule that is not listed may still have been used or "
             "broken."]


def cmd_adherence(repo, bundle, rest, today=None):
    """Print what the changes of this clone say about skills, rules, and checks."""
    opts, operands = parse_options("adherence", rest, ("--since",))
    if operands:
        usage_error(f"adherence: unexpected argument {shown(operands[0])}")
    since = opts.get("--since")
    if since == "":
        usage_error("adherence: --since needs a value")
    found, older = messages(repo, since)
    data = settings_data(repo, bundle)
    manifest = require_manifest(bundle, bundle.relative_to(repo).as_posix() + "/")
    tally = Tally()
    for commit, message in found:
        tally.add(commit, message, skipped_checks(message))
    shallow = git_exact(repo, "rev-parse", "--is-shallow-repository")[0]
    parts = report_parts(tally, manifest.skill_names(),
                         exceptions(data, today or datetime.date.today()), since, older,
                         (shallow or "").strip() == "true")
    print("\n\n".join("\n".join(part) for part in parts))
