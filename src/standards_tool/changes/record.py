# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The review record of a change: its empty form and its check."""
import json, re

from ..foundation import shown

FILE_STATES = ("open", "reviewed", "skipped")
SAFEGUARD_STATES = ("open", "harmless", "approved")
FINDING_STATES = ("open", "fixed", "accepted", "refuted")
SEVERITIES = ("critical", "high", "medium", "low", "info")
FIELDS = {  # table: {key: (type, required)}
    "file": {"path": (str, True), "change": (str, True), "state": (str, True),
             "reason": (str, False)},
    "safeguard": {"file": (str, True), "kind": (str, True), "detail": (str, True),
                  "state": (str, True), "reason": (str, False), "approver": (str, False)},
    "finding": {"file": (str, True), "case": (str, True), "severity": (str, True),
                "state": (str, True), "reason": (str, False), "line": (int, False)},
    "question": {"file": (str, True), "text": (str, True), "line": (int, False)},
    "behavior": {"file": (str, True), "before": (str, True), "after": (str, True),
                 "intended": (bool, True)},
}
NOTES = ("finding", "question", "behavior")
TYPES = {str: "a text", bool: "true or false", int: "a number from 1"}
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
MAX_LINE = 10**9
ENCODED = "bytes:"   # start of a path in percent encoding
HELP = """\
# Review record. Give each file the state "reviewed", or "skipped" with a reason.
# Give each safeguard, a touched test or check, the state "harmless" with a reason,
# or "approved" with a reason and an approver who did not write the change (GIT-076).
# Add each finding, question, and changed behavior as a table of its own:
#
# [[finding]]
# file = "path"
# case = "which input or state leads to which wrong result"
# severity = "critical, high, medium, low, or info"
# state = "open, fixed, accepted, or refuted"
# reason = "needed for accepted and refuted"
# line = 1   # optional
#
# [[question]]   # a doubt without a concrete case
# file = "path"
# text = "what you could not settle"
#
# [[behavior]]
# file = "path"
# before = "what users or callers saw"
# after = "what they see now"
# intended = true
"""


def toml_string(text):
    """A TOML basic string. JSON escapes are valid there; other characters that a
    terminal would not show as they are get one too."""
    quoted = json.dumps(text, ensure_ascii=False)
    return "".join(c if c.isprintable() else f"\\U{ord(c):08X}" for c in quoted)


def percent_encoded(raw):
    return re.sub(rb"[^A-Za-z0-9_.~/-]", lambda m: b"%%%02X" % m.group()[0],
                  raw).decode("ascii")


def record_path(path):
    """The path as the record holds it. A name that is not UTF-8 stands in
    percent encoding after `bytes:`, and so does one that begins like that."""
    raw = path.encode("utf-8", "surrogateescape")
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError:
        return ENCODED + percent_encoded(raw)
    return ENCODED + percent_encoded(raw) if path.startswith(ENCODED) else path


NOT_LOOKED_FOR = """\
# This bundle has no safeguards.toml, so touched tests and checks are not looked for.
"""


def empty_record(base, head, files, places):
    """The record of a change before the review, as TOML. `places` are the touched tests
    and checks, None if nobody looked for them."""
    tables = [f"\n[[file]]\npath = {toml_string(path)}\nchange = \"{change}\"\n"
              'state = "open"\n' for path, change in files.items()]
    tables += [f"\n[[safeguard]]\nfile = {toml_string(path)}\nkind = \"{kind}\"\n"
               f'detail = {toml_string(detail)}\nstate = "open"\n'
               for path, kind, detail in places or []]
    note = NOT_LOOKED_FOR if places is None else ""
    return f'{HELP}{note}\nbase = "{base}"\nhead = "{head}"\n' + "".join(tables)


def has_type(value, kind):
    if kind is int:
        return type(value) is int and 1 <= value <= MAX_LINE
    return isinstance(value, kind)


def is_commit(value):
    return isinstance(value, str) and COMMIT.fullmatch(value) is not None


def check_form(record):
    """(findings about keys and types, {table: its entries without such a finding})."""
    problems = [f"unknown key {shown(key)}; fix: remove it"
                for key in record if key not in ("base", "head", *FIELDS)]
    problems += [f"{key} is not a commit ID; fix: start from a new empty record"
                 for key in ("base", "head") if not is_commit(record.get(key))]
    sound = {}
    for table, fields in FIELDS.items():
        entries, sound[table] = record.get(table, []), []
        if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
            problems.append(f"{table} is not a list of tables; fix: write [[{table}]]")
            continue
        for n, entry in enumerate(entries, 1):
            found = check_entry(f"{table} {n}", entry, fields)
            problems += found
            if not found:
                sound[table].append((n, entry))
    return problems, sound


def check_entry(where, entry, fields):
    problems = [f"{where}: unknown key {shown(key)}; fix: remove it"
                for key in entry if key not in fields]
    for key, (kind, required) in fields.items():
        value = entry.get(key)
        if value is None and not required:
            continue
        if not has_type(value, kind):
            problems.append(f"{where}: {key} is missing or not {TYPES[kind]}; fix: "
                            "correct it")
        elif kind is str and required and not value.strip():
            problems.append(f"{where}: {key} is empty; fix: fill it in")
    return problems


def allowed_value(where, key, value, allowed):
    return [] if value in allowed else [
        f"{where}: {key} is {shown(value)}; fix: use {', '.join(allowed)}"]


def needs_reason(where, entry, states):
    if entry["state"] in states and not entry.get("reason", "").strip():
        return [f"{where}: {entry['state']} without a reason; fix: add reason"]
    return []


def named_paths(record):
    """Paths of all entries, those with a wrong form included: such a file already has
    a finding and is not reported as missing too."""
    entries = record.get("file", [])
    return {e["path"] for e in (entries if isinstance(entries, list) else [])
            if isinstance(e, dict) and isinstance(e.get("path"), str)}


def check_files(record, sound, files):
    """Findings about the list of files: complete, once each, and none open."""
    problems, seen = [], set()
    for _, entry in sound:
        path = entry["path"]
        where = shown(path)
        if path in seen:
            problems.append(f"{where}: listed twice; fix: keep one entry")
            continue
        seen.add(path)
        if path not in files:
            problems.append(f"{where}: not part of the change; fix: remove the entry")
            continue
        if entry["change"] != files[path]:
            problems.append(f"{where}: the file is {files[path]}, not "
                            f"{shown(entry['change'])}; fix: correct change")
        problems += allowed_value(where, "state", entry["state"], FILE_STATES)
        if entry["state"] == "open":
            problems.append(f"{where}: not reviewed; fix: review it, or skip it with a reason")
        problems += needs_reason(where, entry, ("skipped",))
    named = named_paths(record)
    problems += [f"{shown(path)}: missing in the record; fix: add the file and review it"
                 for path in files if path not in named]
    if sound and all(entry["state"] == "skipped" for _, entry in sound):
        problems.append("every file is skipped; fix: review at least one")
    return problems


def check_safeguards(record, sound, places):
    """Findings about the touched tests and checks: complete, once each, and answered."""
    problems, seen = [], set()
    details = {(path, kind): detail for path, kind, detail in places}
    for _, entry in sound:
        at = entry["file"], entry["kind"]
        where = f"{shown(at[0])}: {shown(at[1])}"
        if at in seen:
            problems.append(f"{where}: listed twice; fix: keep one entry")
            continue
        seen.add(at)
        if at not in details:
            problems.append(f"{where}: not part of the change; fix: remove the entry")
            continue
        if entry["detail"] != details[at]:
            problems.append(f"{where}: detail is not {shown(details[at])}; fix: correct it")
        problems += allowed_value(where, "state", entry["state"], SAFEGUARD_STATES)
        if entry["state"] == "open":
            problems.append(f"{where}: state is open; fix: say why it is harmless, or have it "
                            "approved")
        problems += needs_reason(where, entry, SAFEGUARD_STATES[1:])
        if entry["state"] == "approved" and not entry.get("approver", "").strip():
            problems.append(f"{where}: approved without an approver; fix: name who approved it")
    entries = record.get("safeguard", [])
    named = {(e.get("file"), e.get("kind")) for e in (entries if isinstance(entries, list) else [])
             if isinstance(e, dict) and isinstance(e.get("file"), str)
             and isinstance(e.get("kind"), str)}
    return problems + [f"{shown(path)}: {kind}: missing in the record; fix: add it with the "
                       f"detail {shown(detail)}" for path, kind, detail in places
                       if (path, kind) not in named]


def check_notes(sound, known):
    """Findings about the entries of the tables `finding`, `question`, `behavior`."""
    problems = []
    for table in NOTES:
        for n, entry in sound[table]:
            where = f"{table} {n}"
            if entry["file"] not in known:
                problems.append(f"{where}: {shown(entry['file'])} is not a file of the "
                                "repository; fix: correct file")
            if table == "finding":
                problems += allowed_value(where, "severity", entry["severity"], SEVERITIES)
                problems += allowed_value(where, "state", entry["state"], FINDING_STATES)
                problems += needs_reason(where, entry, ("accepted", "refuted"))
    return problems
