# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command change-review."""
import re, sys
from pathlib import Path

from ..formats import load_toml
from ..foundation import (
    fail, finding_exit, git_exact, parse_options, printed, shown, usage_error,
)
from .record import (
    FILE_STATES, FINDING_STATES, NOTES, SEVERITIES, check_files, check_form, check_notes,
    empty_record, is_commit, record_path,
)

CHANGE_KINDS = {"A": "added", "M": "modified", "D": "deleted", "T": "type changed"}
RECORD_BYTES = 50_000_000
LACKS_OBJECTS = ("change-review: this clone does not hold all files of the two commits; "
                 "fix: use a full clone, or fetch what is missing")


def commit_of(repo, ref):
    """Commit ID of a name, or None. A name with two meanings is an error: git would
    silently take one of them, and the list could be too short. HEAD always has one."""
    out, err = git_exact(repo, "-c", "core.warnAmbiguousRefs=true", "rev-parse",
                         "--verify", "--end-of-options", f"{ref}^{{commit}}")
    if ref != "HEAD" and "is ambiguous" in err:
        fail(f"change-review: {shown(ref)} has more than one meaning in this clone; fix: "
             "give the full name, for example refs/heads/main")
    return out.strip() if out and is_commit(out.strip()) else None


def commits(repo, ref):
    """(merge base, head): what the change is compared with, and its last commit."""
    if git_exact(repo, "rev-parse", "--git-dir")[0] is None:
        fail(f"change-review: {repo} is not a git repository; fix: run the command in one")
    head, other = commit_of(repo, "HEAD"), commit_of(repo, ref)
    if head is None or other is None:
        missing = "HEAD" if head is None else shown(ref)
        fail(f"change-review: {missing} names no commit; fix: name a branch or commit "
             "of this clone, or fetch it first")
    base, err = git_exact(repo, "merge-base", other, head)
    if re.search(r"^(?:error|fatal):", err, re.M):   # hints do not count
        fail(LACKS_OBJECTS)
    if not base:
        fail(f"change-review: {shown(ref)} and HEAD have no common commit; fix: name the "
             "branch that the change goes to; in a shallow clone, fetch its history")
    return base.strip(), head


def change_files(repo, base, head):
    """{path as in the record: kind of change}, sorted. A renamed file is one deleted
    and one added."""
    out = git_exact(repo, "diff-tree", "-r", "-z", "--no-renames", "--name-status",
                    "--ignore-submodules=none", base, head)[0]
    if out is None:
        fail(LACKS_OBJECTS)
    parts = out.split("\0")[:-1]
    if not parts:
        fail("change-review: HEAD changes no file; fix: commit the change, or name the "
             "branch it goes to with --base")
    if len(set(parts[1::2])) < len(parts) // 2:
        fail("change-review: git lists a file twice, so a commit is damaged; fix: run git "
             "fsck")
    return dict(sorted((record_path(path), CHANGE_KINDS[kind])
                       for kind, path in zip(parts[::2], parts[1::2])))


def read_record(name):
    try:
        size = Path(name).stat().st_size if Path(name).is_file() else None
        raw = Path(name).read_bytes() if size is not None and size <= RECORD_BYTES else b""
    except (OSError, ValueError):   # no right to read it, or no possible file name
        size = None
    if size is None:
        fail(f"change-review: {shown(name)} is not a file; fix: name the review record")
    if size > RECORD_BYTES:
        fail(f"change-review: {shown(name)} is over {RECORD_BYTES} bytes; fix: shorten "
             "its texts")
    try:
        return load_toml(raw.decode("utf-8"))
    except ValueError as e:
        fail(f"change-review: {shown(name)} is not valid TOML: {e}; fix: correct it")


def known_files(repo, head, files):
    """The changed files and every other file of the last commit: a finding can
    lie in a caller that the change does not touch."""
    out = git_exact(repo, "ls-tree", "-r", "-z", "--name-only", "--full-tree", head)[0]
    if out is None:
        fail(LACKS_OBJECTS)
    return {*files, *map(record_path, out.split("\0"))}


def record_problems(repo, record, base, head, files):
    """Every finding about the record. An entry with a wrong form is not read further,
    and neither is a record of another change."""
    problems, sound = check_form(record)
    if not all(is_commit(record.get(key)) for key in ("base", "head")):
        return problems
    if (record["base"], record["head"]) != (base, head):
        return [*problems, f"the record is for {shown(record['base'][:12])} to "
                f"{shown(record['head'][:12])}, but the change is {base[:12]} to "
                f"{head[:12]}; fix: make a new record and review what changed since"]
    problems += check_files(record, sound["file"], files)
    if any(sound[table] for table in NOTES):
        problems += check_notes(sound, known_files(repo, head, files))
    return problems


def stated(entries, states):
    counts = [(sum(e["state"] == s for e in entries), s) for s in states]
    return ", ".join(f"{n} {s}" for n, s in counts if n) or "none"


def path_text(path):
    """A path in the output; a backslash is escaped, as in an escaped line break."""
    return shown(path) if "\\" in path else printed(path)


def place(entry):
    return path_text(entry["file"]) + (f":{entry['line']}" if "line" in entry else "")


def write_utf8(text):
    """Print in UTF-8, whatever the settings of the terminal: the output is a file or
    goes into a pull request."""
    sys.stdout.buffer.write(text.encode("utf-8", "backslashreplace"))
    sys.stdout.buffer.flush()


def summary(record, ref, base, head):
    """The lines that are printed for a complete record."""
    entries, findings = record["file"], record.get("finding", [])
    questions, behaviors = record.get("question", []), record.get("behavior", [])
    yield f"change: {base} to {head}"
    yield f"compared with: {printed(ref)}"
    yield f"files: {len(entries)} ({stated(entries, FILE_STATES)})"
    for entry in entries:
        if entry["state"] == "skipped":
            yield f"  skipped: {path_text(entry['path'])}: {printed(entry['reason'])}"
    yield f"findings: {stated(findings, FINDING_STATES)}"
    for state in ("open", "accepted"):
        for severity in SEVERITIES:
            for e in findings:
                if (e["state"], e["severity"]) == (state, severity):
                    why = f" (reason: {printed(e['reason'])})" if state == "accepted" else ""
                    yield f"  {state}, {severity}: {place(e)}: {printed(e['case'])}{why}"
    yield f"questions: {len(questions) or 'none'}"
    for e in questions:
        yield f"  {place(e)}: {printed(e['text'])}"
    yield f"changed behavior: {len(behaviors) or 'none'}"
    for e in behaviors:
        yield (f"  {'intended' if e['intended'] else 'not intended'}: {place(e)}: "
               f"{printed(e['before'])} -> {printed(e['after'])}")


def cmd_change_review(repo, rest):
    """Print the empty review record of a change, or check a filled one."""
    opts, operands = parse_options("change-review", rest, ("--base", "--check"))
    if operands or "--base" not in opts:
        usage_error("change-review: expected --base <ref> [--check <record>]")
    base, head = commits(repo, opts["--base"])
    files = change_files(repo, base, head)
    if "--check" not in opts:
        write_utf8(empty_record(base, head, files))
        return
    record = read_record(opts["--check"])
    problems = record_problems(repo, record, base, head, files)
    if problems:
        finding_exit([f"change-review: {p}" for p in problems])
    lines = summary(record, opts["--base"], base, head)
    write_utf8("".join(f"{line}\n" for line in lines))
