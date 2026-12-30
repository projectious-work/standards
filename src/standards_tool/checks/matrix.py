# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The matrix of checks: its data in the bundle, and the table [checks] of a repository."""
import datetime, json

from ..formats import load_toml, validate
from ..foundation import SETTINGS_SCHEMA, inside, read, read_inside, shown

CHECK_DATA = "checks.toml"
DUE = "always"
STRENGTH = ("never", "changed", DUE)   # from weak to strong


def read_check_data(bundle):
    """(data, schema errors) of the bundle's matrix; (None, []) without one."""
    path = bundle / CHECK_DATA
    if not path.is_file():
        return None, []
    if not (bundle / SETTINGS_SCHEMA).is_file():
        return None, [("(top level)", f"{SETTINGS_SCHEMA} is missing", "reinstall the standards")]
    try:
        data = load_toml(read_inside(bundle, path))
    except ValueError as e:
        return None, [("(top level)", f"cannot be read ({e})", "correct the file")]
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema["$defs"]["check_matrix"], schema, [], errors)
    return data, errors


def lint_check_data(bundle, defined):
    """Findings in the bundle's matrix; none for a bundle without one."""
    data, errors = read_check_data(bundle)
    if data is not None and not errors:
        known = json.loads(read(bundle / SETTINGS_SCHEMA))["$defs"]
        errors += missing_names(data, known)
        rules = [("core_rule", data["core_rule"])]
        presets = tuple(known["check_matrix"]["properties"]["check"]["items"]["properties"])
        for row in data["check"]:
            rules.append((row["id"], row["rule"]))
            errors += [(row["id"], f"belongs to the core at {o}, but is {row[p][o]} in {p}",
                        "set it to always") for p in presets if isinstance(row.get(p), dict)
                       for o in row.get("core", []) if row[p][o] != DUE]
        errors += [(at, f"{shown(rule)} is not a defined rule ID", "name a rule of the standards")
                   for at, rule in rules if rule not in defined]
    return [f"{CHECK_DATA}: {a}: {c}; fix: {f}" for a, c, f in errors]


def missing_names(data, known):
    """Names that the settings schema knows and the data lacks, or holds twice."""
    ids = [row["id"] for row in data["check"]]
    errors = [(name, "listed twice", "keep one entry")
              for i, name in enumerate(ids) if name in ids[:i]]
    for what, names, wanted in (
            ("check", ids, known["check_values"]["properties"]),
            ("occasion", data["occasions"], known["check_preset"]["properties"])):
        errors += [(name, f"is a key of {SETTINGS_SCHEMA}, but no {what} here",
                    "add it, or remove the key") for name in wanted if name not in names]
    return errors


def has_exception(settings, rule, today):
    """Whether an exception to the rule is in force. Entries with a wrong form do not
    count; the schema reports them."""
    repository = settings.get("repository")
    entries = repository.get("exceptions", []) if isinstance(repository, dict) else []
    return any(e["rule"] == rule and datetime.date.fromisoformat(e["expires"]) >= today
               for e in entries)


def preset_name(settings, bundle):
    """The preset that applies: the one named in [checks], else the schema's default."""
    schema = json.loads(read(bundle / SETTINGS_SCHEMA))
    default = schema["properties"]["checks"]["properties"]["preset"]["default"]
    return settings.get("checks", {}).get("preset", default)


def weak_cells(data, settings, today):
    """[(occasion, check, value)] of the core cells that are weakened without an
    exception; these values do not apply."""
    if has_exception(settings, data["core_rule"], today):
        return []
    table = settings.get("checks", {})
    return [(o, row["id"], table[o][row["id"]]) for o in data["occasions"]
            for row in data["check"] if o in row.get("core", [])
            and table.get(o, {}).get(row["id"], DUE) != DUE]


def plan_of(data, settings, preset, today):
    """{check: {occasion: value in force}}. `settings` fits the schema."""
    table = settings.get("checks", {})
    refused = {(o, check) for o, check, _ in weak_cells(data, settings, today)}
    return {row["id"]: {o: row[preset][o] if (o, row["id"]) in refused
                        else table.get(o, {}).get(row["id"], row[preset][o])
                        for o in data["occasions"]} for row in data["check"]}


def target_settings(data, content):
    """What counts of the settings of a target branch, in the form of the schema, whatever
    release wrote them; None if they cannot be read. Names that this bundle does not know
    are left out, and values that it does not know count as the strongest one."""
    table = content.get("checks", {})
    if not isinstance(table, dict):
        return None
    if "checks" not in content:
        return {}
    ids = [row["id"] for row in data["check"]]
    checks = {o: {check: value if value in STRENGTH else DUE for check, value in (
                  table[o].items() if isinstance(table[o], dict) else [(i, DUE) for i in ids])
                  if check in ids} for o in data["occasions"] if o in table}
    preset = table.get("preset")
    if isinstance(preset, str) and isinstance(data["check"][0].get(preset), dict):
        checks["preset"] = preset
    repository = content.get("repository")
    entries = repository.get("exceptions") if isinstance(repository, dict) else None
    return {"checks": checks, "repository": {"exceptions": [
        e for e in (entries if isinstance(entries, list) else [])
        if isinstance(e, dict) and isinstance(e.get("rule"), str) and is_day(e.get("expires"))]}}


def is_day(value):
    try:
        return isinstance(value, str) and bool(datetime.date.fromisoformat(value))
    except ValueError:
        return False


def compared_plan(data, settings, target, bundle, today):
    """(plan, {check: {occasion: (value here, value in the target)}} where the target is
    stronger). `target` holds its settings, or None if there is nothing to compare with.
    If only one side has a table [checks], the other one asks for nothing."""
    target = target or {}
    nothing = {row["id"]: dict.fromkeys(data["occasions"], STRENGTH[0]) for row in data["check"]}
    if "checks" not in target:
        return plan_of(data, settings, preset_name(settings, bundle), today), {}
    there = plan_of(data, target, preset_name(target, bundle), today)
    here = (plan_of(data, settings, preset_name(settings, bundle), today)
            if "checks" in settings else nothing)
    plan, weaker = {}, {}
    for check, cells in here.items():
        plan[check] = {o: max(value, there[check][o], key=STRENGTH.index)
                       for o, value in cells.items()}
        weaker[check] = {o: (value, there[check][o]) for o, value in cells.items()
                         if plan[check][o] != value}
    return plan, weaker


def is_entry_point(repo, path):
    try:
        return path.is_file() and inside(repo, path)
    except (OSError, ValueError):   # no possible file name
        return False


def check_table(repo, bundle, settings, today):
    """(key path, cause, fix) of each problem of the table [checks]."""
    table = settings.get("checks")
    if table is None:
        return []
    errors = []
    if not is_entry_point(repo, repo / table["runner"]):
        errors.append(("checks.runner", f"{shown(table['runner'])} is no file in this repository",
                       "create the entry point (VER-067) or correct the path"))
    data, broken = read_check_data(bundle)
    if data is None and not broken:
        errors.append(("checks", f"the installed standards have no {CHECK_DATA}",
                       "install a release that has it, or remove the table"))
    elif not broken:
        errors += [(f"checks.{o}.{check}", f"{value} is weaker than the core", "remove it, or "
                    f"add a reviewed exception to {data['core_rule']} (PRF-005)")
                   for o, check, value in weak_cells(data, settings, today)]
    return errors
