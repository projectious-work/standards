# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command config."""
import datetime, json, sys

from ..formats import load_toml
from ..foundation import (
    OUTSIDE, SETTINGS, finding_exit, inside, read, shown, usage_error,
)
from .tunable import (
    list_findings, read_setting_list, resolve, settings_schema_errors,
)


def parse_config(rest):
    """(key or None, explain, json) of the arguments."""
    options = [a for a in rest if a.startswith("-")]
    keys = [a for a in rest if not a.startswith("-")]
    if not set(options) <= {"--explain", "--json"} or len(set(options)) < len(options) \
            or len(keys) > 1:
        usage_error(f"config: unexpected arguments {' '.join(rest)}; expected "
                    "[<key>] [--explain] [--json]")
    return keys[0] if keys else None, "--explain" in options, "--json" in options


def settings_data(repo, bundle):
    """The repository's standards.toml; exit 1 when it is not valid."""
    path = repo / SETTINGS
    if path.is_symlink() and not path.exists() or path.is_dir():
        finding_exit([f"{SETTINGS}: is not a regular file; fix: replace it with one"])
    if not path.is_file():
        print(f"warning: {SETTINGS}: missing, the defaults apply; fix: create it "
              "(PRF-001)", file=sys.stderr)
        return {}
    if not inside(repo, path):
        finding_exit([f"{SETTINGS}: {OUTSIDE}"])
    try:
        data = load_toml(read(path))
    except OSError as e:
        finding_exit([f"{SETTINGS}: cannot be read ({e.strerror}); fix: correct its "
                      "access rights"])
    except ValueError as e:
        finding_exit([f"{SETTINGS}: not valid TOML ({e}); fix: correct the syntax"])
    errors = settings_schema_errors(bundle, data)
    if errors:
        finding_exit([f"{SETTINGS}: {a}: {c}; fix: {f}" for a, c, f in errors])
    return data


def cmd_config(repo, bundle, rest, today=None):
    """Print the values in force, one setting or all of them."""
    key, explain, as_json = parse_config(rest)
    listed, errors = read_setting_list(bundle)
    if errors:
        finding_exit(list_findings(errors))
    entries = listed["setting"]
    if not entries:
        finding_exit(["config: this bundle has no settings.toml; fix: read "
                      f"{SETTINGS}"])
    if key is not None:
        entries = [e for e in entries if e["key"] == key]
        if not entries:
            finding_exit([f"config: unknown setting {shown(key)}; fix: run config "
                          "without a key to list all"])
    data, rows = settings_data(repo, bundle), []
    for entry in entries:
        value, origin, finding = resolve(entry, data, today or datetime.date.today())
        if finding:
            print("warning: {}: {}: {}; fix: {}".format(SETTINGS, *finding),
                  file=sys.stderr)
        rows.append({"key": entry["key"], "value": value, "origin": origin,
                     "company_default": entry["default"], "rule": entry["rule"],
                     "policy": entry["policy"], "stricter": entry.get("stricter"),
                     "title": entry["title"]})
    if as_json:
        print(json.dumps(rows if key is None else rows[0], indent=2))
        return
    for row in rows:
        value = json.dumps(row["value"])
        if explain:
            policy = row["policy"] + (f", {row['stricter']} is stricter"
                                      if row["stricter"] else "")
            print(f"{row['key']} = {value}\n  {row['title']}\n  from: {row['origin']}; "
                  f"company default: {json.dumps(row['company_default'])}\n  rule: "
                  f"{row['rule']}; policy: {policy}")
        elif key is None:
            print(f"{row['key']} = {value}")
        else:
            print(shown(row["value"]) if isinstance(row["value"], str) else value)
