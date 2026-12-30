# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The proof of the checks: lines of text that name an occasion, a tree, and results."""
import re

from ..foundation import shown
from .matrix import DUE, compared_plan, read_check_data

PROOF_BYTES = 1_000_000
RELEASES = ("release", "release-lts")
HEAD_START, ENTRY_START = "Checks: ", "Check: "
HEAD_FORM = re.compile(r"Checks: (\S+) ([0-9a-fA-F]{40}|[0-9a-fA-F]{64})")
RESULTS = {"passed": re.compile(r"passed [1-9][0-9]{0,8}"),
           "empty": re.compile(r"passed 0: (?P<reason>.*)", re.S),
           "not applicable": re.compile(r"not-applicable: (?P<reason>.*)", re.S),
           "skipped": re.compile(r"skipped by (?P<name>[^:]*): (?P<reason>.*)", re.S)}
REASON_MAX = 200
CHECK_ID = re.compile(r"[a-z0-9-]{1,64}")


def no_matrix():
    return "this bundle has no checks.toml; fix: install a release of the standards that has it"


def bad_text(value):
    """Whether a name or reason breaks the format."""
    return (not 1 <= len(value) <= REASON_MAX or not value.isprintable()
            or value != value.strip(" "))


def parse_entry(line, checks):
    """({check, result, name, reason}, None) of a line 'Check: ', or (None, cause)."""
    check, _, rest = line.removeprefix(ENTRY_START).partition(" ")
    if check not in checks:
        return None, f"{shown(check)} is no check"
    for result, form in RESULTS.items():
        m = form.fullmatch(rest)
        if m:
            texts = m.groupdict()
            wrong = [key for key, value in texts.items() if bad_text(value)]
            if wrong:
                return None, (f"the {wrong[0]} is not 1 to {REASON_MAX} printable characters: "
                              f"{shown(texts[wrong[0]][:REASON_MAX])}")
            return {"check": check, "result": result, "line": line, **texts}, None
    return None, f"{shown(rest[:REASON_MAX])} is no result"


def skipped_checks(text):
    """The checks that a commit message calls skipped, each once, in the order of the
    text: whatever the rest of the proof says, and also checks this bundle does not know."""
    found = {}   # a dict, because a message can hold very many
    for _, line in proof_lines(text):
        check = line.removeprefix(ENTRY_START).partition(" ")[0]
        entry = (parse_entry(line, {check})[0]
                 if line.startswith(ENTRY_START) and CHECK_ID.fullmatch(check) else None)
        if entry and entry["result"] == "skipped":
            found[check] = None
    return list(found)


def proof_lines(text):
    """[(number, line)] of the proof in a text; only a line feed ends a line."""
    lines = text.split("\n")
    lines = [line.removesuffix("\r") for line in lines[:-1]] + lines[-1:]
    return [(n, line) for n, line in enumerate(lines, 1) if line.startswith((HEAD_START, ENTRY_START))]


def read_proof(lines, occasions, checks):
    """((occasion, tree) or None, entries, checks that a faulty line names, findings)."""
    head, entries, named, findings = None, [], set(), []
    for number, line in lines:
        if line.startswith(HEAD_START):
            m = HEAD_FORM.fullmatch(line)
            if m and m.group(1) in occasions:
                head, cause = (m.group(1), m.group(2).lower()), None
            else:
                cause = (f"{shown(m.group(1)[:REASON_MAX])} is no occasion" if m else
                         "it does not name one occasion and one tree")
        else:
            entry, cause = parse_entry(line, checks)
            if entry:
                entries.append(entry)
            else:
                named.add(line.removeprefix(ENTRY_START).partition(" ")[0])
        if cause:
            findings.append(f"line {number}: {cause}; fix: write the line as VER-068 shows")
    return head, entries, named, findings


def entry_problem(row, value, occasion, occasions, found):
    """(cause, fix) of the results of one check, or None."""
    core = occasion in row.get("core", []) and value == DUE
    if len(found) > 1:
        return "has more than one result", "keep the one of the last run"
    if not found:
        return None if value == "never" else ("has no result", "run the entry point again")
    result = found[0]["result"]
    if result == "not applicable" and value == DUE:
        return f"was not run, but always runs at {occasion}", "run the check"
    if result == "empty" and core and not row.get("may_be_empty"):
        return "passed 0 items, but belongs to the core", "make the check select its items"
    if result == "skipped" and core and (
            occasion in RELEASES or set(row["core"]) == set(occasions)):
        return f"belongs to the core and cannot be skipped at {occasion}", "run the check"
    return None


def judge_proof(text, name, occasion, tree, settings, bundle, today, target=None, base=None):
    """(findings, lines of the proof) of a text: first the line 'Checks: ', then the
    others in their order. `text` holds the bytes,
    or None where there are none to read; `name` is what the caller calls them.
    `settings` is a standards.toml that fits the schema; `target` holds what counts of the
    settings of the target branch, which the caller calls `base`."""
    data, broken = read_check_data(bundle)
    if data is None or broken:
        return [no_matrix()], []
    try:
        content = text.decode("utf-8") if text is not None and len(text) <= PROOF_BYTES else None
    except ValueError:
        content = None
    if content is None:
        return [f"{shown(name)} is missing, no regular file, no UTF-8 text, or larger than "
                f"{PROOF_BYTES:,} bytes; fix: name the text with the proof"], []
    lines = proof_lines(content)
    heads = sum(line.startswith(HEAD_START) for _, line in lines)
    if heads != 1:
        return [f"{shown(name)} holds " + (
            "more than one line 'Checks: '; fix: keep the proof of this state only" if heads else
            "no line 'Checks: '; fix: run the entry point and use the lines it prints")], []
    head, entries, named, findings = read_proof(lines, data["occasions"],
                                                {row["id"] for row in data["check"]})
    if head and head[0] != occasion:
        return [*findings, f"the proof is for {head[0]}, not for {occasion}; fix: run the entry "
                f"point with {occasion}"], []
    if head and head[1] != tree:
        findings.append(f"the proof belongs to other files (tree {head[1][:12]}, here "
                        f"{tree[:12]}); fix: run the checks on this commit")
    plan, weaker = compared_plan(data, settings, target, bundle, today)
    for row in data["check"]:
        found = [e for e in entries if e["check"] == row["id"]]
        problem = None if row["id"] in named else entry_problem(
            row, plan[row["id"]][occasion], occasion, data["occasions"], found)
        if problem and not found and weaker.get(row["id"], {}).get(occasion, ("",))[0] == "never":
            problem = problem[0], f"run the entry point with --base {shown(base)}"
        if problem:
            findings.append(f"{row['id']}: {problem[0]}; fix: {problem[1]}")
    return findings, [next(line for _, line in lines if line.startswith(HEAD_START)),
                      *(e["line"] for e in entries)]
