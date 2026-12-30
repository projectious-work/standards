# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command change-review."""
import re, sys
from pathlib import Path

from ..formats import load_toml
from ..foundation import (
    SETTINGS, fail, finding_exit, git_blobs, git_exact, parse_options, printed, shown, usage_error,
)
from .places import FILE_BYTES, Comparison
from .record import (
    FILE_STATES, FINDING_STATES, NOTES, SAFEGUARD_STATES, SEVERITIES, check_files, check_form,
    check_notes, check_safeguards, empty_record, is_commit, record_path,
)
from .safeguards import load_safeguards

CHANGE_KINDS = {"A": "added", "M": "modified", "D": "deleted", "T": "type changed"}
RECORD_BYTES = 50_000_000
TOGETHER = 200   # files whose text is in memory at the same time
SUBMODULE = "160000"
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


def entry_points(repo, commits):
    """The paths of [checks] runner in the settings of these commits. Settings that
    cannot be read name none; other commands report them."""
    for commit in commits:
        text = git_exact(repo, "cat-file", "blob", f"{commit}:{SETTINGS}")[0]
        try:
            checks = load_toml(text or "").get("checks")
        except (ValueError, RecursionError):
            continue
        runner = checks.get("runner") if isinstance(checks, dict) else None
        if isinstance(runner, str) and runner.strip():
            yield runner.removeprefix("./")


def touched(repo, safeguards, base, head):
    """[(path as in the record, kind, detail)]: the tests and checks that the change
    touches."""
    out = git_exact(repo, "diff-tree", "-r", "-z", "--raw", "--no-abbrev", "--no-renames",
                    "--ignore-submodules=none", base, head)[0]
    if out is None:
        fail(LACKS_OBJECTS)
    comparison = Comparison(safeguards, entry_points(repo, (base, head)))
    parts, files = out.split("\0")[:-1], []
    for state, path in zip(parts[::2], parts[1::2]):
        modes, ids = state[1:].split(" ")[:2], state.split(" ")[2:4]
        if comparison.is_relevant(path):
            # Only zeros stand for a file that is not there.
            files.append((path, [i if m != SUBMODULE and i.strip("0") else None
                                 for m, i in zip(modes, ids)]))
    for n in range(0, len(files), TOGETHER):
        chunk = files[n:n + TOGETHER]
        blobs = git_blobs(repo, [i for _, ids in chunk for i in ids if i], FILE_BYTES)
        if None in blobs.values():
            fail(LACKS_OBJECTS)
        for path, ids in chunk:
            before, after = (blobs[i] if i else None for i in ids)
            if before is not None or after is not None:
                comparison.add(path, before, after)
    return sorted_places(comparison.places())


def sorted_places(places):
    """With the paths of the record, in the order of its files."""
    return sorted(((record_path(path), kind, detail) for path, kind, detail in places),
                  key=lambda place: place[0])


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


def record_problems(repo, record, base, head, files, places):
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
    problems += check_safeguards(record, sound["safeguard"], places or [])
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


def summary(record, ref, base, head, looked):
    """The lines that are printed for a complete record. `looked` says whether touched
    tests and checks were looked for."""
    safeguards = record.get("safeguard", [])
    entries, findings = record["file"], record.get("finding", [])
    questions, behaviors = record.get("question", []), record.get("behavior", [])
    yield f"change: {base} to {head}"
    yield f"compared with: {printed(ref)}"
    yield f"files: {len(entries)} ({stated(entries, FILE_STATES)})"
    for entry in entries:
        if entry["state"] == "skipped":
            yield f"  skipped: {path_text(entry['path'])}: {printed(entry['reason'])}"
    yield ("tests and checks: "
           + (stated(safeguards, SAFEGUARD_STATES) if looked else "not looked for"))
    for e in safeguards:
        who = f" by {printed(e['approver'])}" if e["state"] == "approved" else ""
        yield (f"  {e['state']}{who}: {path_text(e['file'])}: {e['kind']}: "
               f"{printed(e['detail'])} (reason: {printed(e['reason'])})")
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


def cmd_change_review(repo, bundle, rest):
    """Print the empty review record of a change, or check a filled one."""
    opts, operands = parse_options("change-review", rest, ("--base", "--check"))
    if operands or "--base" not in opts:
        usage_error("change-review: expected --base <ref> [--check <record>]")
    base, head = commits(repo, opts["--base"])
    files = change_files(repo, base, head)
    try:
        safeguards = load_safeguards(bundle)
    except ValueError as e:
        fail(f"change-review: {e}")
    places = touched(repo, safeguards, base, head) if safeguards else None
    if places is None:
        print("note: change-review: this bundle has no safeguards.toml, so touched tests and "
              "checks are not listed", file=sys.stderr)
    if "--check" not in opts:
        write_utf8(empty_record(base, head, files, places))
        return
    record = read_record(opts["--check"])
    problems = record_problems(repo, record, base, head, files, places)
    if problems:
        finding_exit([f"change-review: {p}" for p in problems])
    lines = summary(record, opts["--base"], base, head, places is not None)
    write_utf8("".join(f"{line}\n" for line in lines))
