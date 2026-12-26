# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The checks of models.toml in a repository."""
import datetime

from ..formats import load_toml
from ..foundation import SETTINGS, read, read_inside
from ..theme import load_theme
from .data import (
    MODEL_DATA, MODEL_FILE, Choice, lint_model_data, load_model_file, printable,
    refresh_skill, same_text,
)
from .drawings import charts_are_old
from .values import benchmark_quality, own_results


def check_models(repo, bundle, problems, warnings, today=None, charts=True):
    """Validate models.toml and warn when it is old (MRT-001 to MRT-015).
    Return the choice when it has no error, else None."""
    path = repo / MODEL_FILE
    if not (path.exists() or path.is_symlink()) or not (bundle / MODEL_DATA).is_file() \
            or lint_model_data(bundle):         # reported by the bundle lint
        return None
    found, warned = [], []
    data = load_model_file(repo, bundle, found)
    choice = None
    if data is not None:
        choice = Choice(data, load_toml(read(bundle / MODEL_DATA)))
        declared = declared_agents(repo)
        for table, value in data.items():       # in the order of the file (STR-018)
            if table == "selection":
                check_selection(choice, found)
            elif isinstance(value, list):
                check_records(choice, declared, table, found)
        remind(choice, f"run {refresh_skill(bundle)}", today or datetime.date.today(), warned)
        theme = load_theme(repo, bundle, []) if charts and not found else None
        if theme and charts_are_old(repo, choice, theme):   # else reported by check_theme
            warned.append("docs/models/ does not match models.toml or the theme; fix: run "
                          "standards.py model-charts (MRT-014)")
    problems += [f"{MODEL_FILE}: {printable(f)}" for f in found]
    warnings += [f"{MODEL_FILE}: {printable(w)}" for w in warned]
    return None if found else choice


def declared_agents(repo):
    """(model identifiers, services) of the [agents] table, or None when
    standards.toml cannot be read; that is reported by the settings check."""
    try:
        agents = load_toml(read_inside(repo, repo / SETTINGS)).get("agents", {})
        return list(agents.get("models", {}).values()), list(agents.get("ai_services", []))
    except (OSError, ValueError, AttributeError, TypeError):
        return None


def unknown(at, what, value):
    return f"{at}: unknown {what} {value}; fix: use a listed one (MRT-005)"


def check_selection(choice, found):
    selection = choice.data["selection"]
    if selection["focus"] not in [f["id"] for f in choice.rules["focus"]]:
        found.append(unknown("selection.focus", "focus", selection["focus"]))
    found += [unknown(f"selection.weights.{t}", "task type", t)
              for t in selection.get("weights", {}) if t not in choice.titles]


def check_exclusion(choice, _declared, entry, found):
    found += [f"model {m['id']}: excluded by {entry['match']}; fix: remove the "
              "model with its data, or the exclusion (MRT-003)"
              for m in choice.models if same_text(entry["match"]) in choice.names(m)]


def check_access(_choice, declared, entry, found):
    if declared and "service" in entry and entry["service"] not in declared[1]:
        found.append(f"access {entry['name']}: service {entry['service']} is not in "
                     f"agents.ai_services of {SETTINGS}; fix: declare it after the "
                     "owner approved it, or remove the access (ABL-015)")


def check_scale(_choice, _declared, entry, found):
    if entry["min"] >= entry["max"]:
        found.append(f"benchmark {entry['id']}: min is not below max; fix: correct "
                     "the scale (MRT-005)")


RECORD_KEYS = {"model": ("id",), "benchmark": ("id",), "price": ("model",),
               "score": ("model", "level", "benchmark"), "route": ("task",)}


def check_records(choice, declared, table, found):
    """All findings about the entries of one table, entry by entry."""
    own = {"exclude": check_exclusion, "access": check_access,
           "benchmark": check_scale, "route": check_route}
    seen = {}
    for i, entry in enumerate(choice.data[table]):
        at = f"{table}[{i}]"
        check_references(choice, at, entry, found)
        if table in ("score", "result"):
            check_amounts(choice, at, entry, found)
        if table in own:
            own[table](choice, declared, entry, found)
        if table in RECORD_KEYS:
            key = tuple(entry[k] for k in RECORD_KEYS[table])
            seen[key] = seen.get(key, 0) + 1
            if seen[key] == 2:
                found.append(f"{table}: {' '.join(key)} listed twice; fix: keep one "
                             "entry (MRT-005)")


def check_references(choice, at, entry, found):
    for prefix in ("", "fallback-"):
        model, level = entry.get(prefix + "model"), entry.get(prefix + "level")
        if model is not None and model not in choice.by_id:
            found.append(unknown(f"{at}.{prefix}model", "model", model))
        elif None not in (model, level) and level not in choice.by_id[model]["levels"]:
            found.append(f"{at}.{prefix}level: {model} has no level {level}; fix: use "
                         f"one of {', '.join(choice.by_id[model]['levels'])} (MRT-005)")
    if "task" in entry and entry["task"] not in choice.titles:
        found.append(unknown(f"{at}.task", "task type", entry["task"]))
    found += [unknown(f"{at}.tasks", "task type", t) for t in entry.get("tasks", [])
              if t not in choice.titles]


def check_amounts(choice, at, entry, found):
    if "benchmark" in entry:
        scale = next((b for b in choice.benchmarks if b["id"] == entry["benchmark"]), None)
        if scale is None:
            found.append(unknown(f"{at}.benchmark", "benchmark", entry["benchmark"]))
        elif scale["min"] < scale["max"] and not (
                scale["min"] <= entry["value"] <= scale["max"]):
            found.append(f"{at}.value: {entry['value']} lies outside {scale['min']} to "
                         f"{scale['max']}; fix: correct the value or the scale (MRT-005)")
    elif entry["accepted"] > entry["started"]:
        found.append(f"{at}.accepted: more tasks accepted than started; fix: correct "
                     "the counts (MRT-005)")


def check_route(choice, declared, route, found):
    default = (route["model"], route["level"])
    fallback = (route.get("fallback-model"), route.get("fallback-level"))
    cause = ""
    if (fallback[0] is None) != (fallback[1] is None):
        cause = "only one fallback key"
    elif fallback == default:
        cause = "the fallback equals the default"
    if cause:
        found.append(f"route {route['task']}: {cause}; fix: name another model or level "
                     "with both fallback keys, or neither (MRT-012)")
    for config in (default, *([] if cause or fallback[0] is None else [fallback])):
        if config[1] in choice.by_id.get(config[0], {}).get("levels", []):
            check_routed(choice, declared, route, config, found)


def check_routed(choice, declared, route, config, found):
    """One model of a route: usable, declared, and with evidence (STR-010,
    STR-011)."""
    (name, level), at = config, f"route {route['task']}"
    model = choice.by_id[name]
    if model["status"] == "retired":
        found.append(f"{at}: {name} is retired; fix: choose an active model (MRT-012)")
    elif model.get("reference"):
        found.append(f"{at}: {name} is an earlier model, only for comparison; fix: "
                     "choose a model without reference = true (MRT-023)")
    elif not choice.usable(model):
        found.append(f"{at}: no access offers {name}; fix: add the access, or choose a "
                     "usable model (MRT-004)")
    if declared is not None and name not in declared[0]:
        found.append(f"{at}: {name} is not in agents.models of {SETTINGS}; fix: declare "
                     "it after the owner approved it, or choose a declared model "
                     "(ABL-015)")
    basis, task = route["basis"], route["task"]
    if task not in choice.titles or any(b["min"] >= b["max"] for b in choice.benchmarks):
        return      # reported above
    lacks = {"own": own_results(choice, config, task)[0] < choice.rules["min_results"],
             "benchmark": benchmark_quality(choice, config, task) is None,
             "owner": False}
    if lacks[basis]:
        found.append(f"{at}: no {basis} evidence for {name} at level {level}; fix: add "
                     "it, or choose another model or basis (MRT-012)")


def remind(choice, skill, today, warned):
    """Warnings that depend on the date, and own models without data."""
    if "refreshed" not in choice.data:
        warned.append(f"never refreshed; fix: {skill} (MRT-015)")
    else:
        days = (today - datetime.date.fromisoformat(choice.data["refreshed"])).days
        if days < 0:
            warned.append("refreshed lies in the future; fix: correct the date (MRT-015)")
        elif days > choice.max_age:
            warned.append(f"last refreshed {days} day(s) ago, limit {choice.max_age}; "
                          f"fix: {skill} (MRT-015)")
        known = {n for m in choice.models for n in choice.names(m)}
        known |= {same_text(e["match"]) for e in choice.data.get("exclude", [])}
        warned += [f"selection.add: no data for {a}; fix: {skill}, or correct the name "
                   "(MRT-007)" for a in choice.data["selection"].get("add", [])
                   if same_text(a) not in known]
    for route in choice.data.get("route", []):
        for name in dict.fromkeys((route["model"], route.get("fallback-model"))):
            model = choice.by_id.get(name, {})
            if "retires" in model and model["status"] != "retired":
                warned.append(f"route {route['task']}: {name} retires on "
                              f"{model['retires']}; fix: {skill} (MRT-015)")
