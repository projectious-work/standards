# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The repository's standards.toml."""
import datetime, json, re

from ..checks import check_table
from ..formats import check_schema_keywords, load_toml, validate
from ..foundation import OUTSIDE, SETTINGS, SETTINGS_SCHEMA, inside, read
from .tunable import policy_findings

SETTINGS_EXAMPLE = """\
schema = 1

[repository]
profiles = ["cli"]

[approval]
mode = "owner"
"""


def check_settings(repo, bundle, defined, retired, today=None):
    """Return problems in <repo>/standards.toml as 'location: cause; fix'."""
    path, schema_path = repo / SETTINGS, bundle / SETTINGS_SCHEMA
    if not path.is_file():
        example = "\n".join(("    " + l).rstrip() for l in SETTINGS_EXAMPLE.splitlines())
        return [f"{SETTINGS}: missing; fix: create it in the repository root, "
                f"for example:\n{example}"]
    if not schema_path.is_file():
        return [f"{schema_path}: missing; fix: reinstall the standards"]
    if not inside(repo, path):
        return [f"{SETTINGS}: {OUTSIDE}"]
    try:
        data = load_toml(read(path))
    except ValueError as e:
        return [f"{SETTINGS}: not valid TOML ({e}); fix: correct the syntax"]
    errors, schema = [], json.loads(read(schema_path))
    check_schema_keywords(schema)
    validate(data, schema, schema, [], errors)
    today = today or datetime.date.today()
    if not errors:
        errors += policy_findings(bundle, data, today)
        errors += check_table(repo, bundle, data, today)
    repository = data.get("repository")
    exceptions = (repository.get("exceptions", [])
                  if isinstance(repository, dict) else [])
    for i, exc in enumerate(exceptions if isinstance(exceptions, list) else []):
        if not isinstance(exc, dict):
            continue
        at = f"repository.exceptions[{i}]"
        rule = exc.get("rule")
        if isinstance(rule, str) and rule not in defined:
            cause = ("is retired" if rule in retired
                     else "is not a defined rule ID")
            errors.append((f"{at}.rule", f"{rule!r} {cause}",
                           "name a rule ID defined in the standards, or "
                           "remove the exception"))
        raw = exc.get("expires")
        if not (isinstance(raw, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw)):
            continue  # reported by the schema as not a date
        try:
            expires = datetime.date.fromisoformat(raw)
        except ValueError:
            continue
        if expires < today:
            errors.append((f"{at}.expires", f"exception expired on {expires}",
                           "renew it with a fresh approval or remove it"))
    return [f"{SETTINGS}: {a}: {c}; fix: {f}" for a, c, f in errors]
