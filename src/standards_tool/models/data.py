# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The project file models.toml and the data of the bundle, read and indexed."""
import json, math, re
from fractions import Fraction

from ..formats import check_schema_keywords, load_toml, validate
from ..foundation import MANIFEST, inside, read

MODEL_FILE = "models.toml"
MODEL_DATA = "model-routing.toml"
MODEL_SCHEMA = "schemas/model-routing-v1.schema.json"
MODEL_FILE_LIMIT = 1_000_000


def model_schema_errors(data, part, bundle):
    """(key path, cause, fix) for every violation of $defs.<part>."""
    schema = json.loads(read(bundle / MODEL_SCHEMA))
    check_schema_keywords(schema)
    errors = []
    validate(data, schema["$defs"][part], schema, [], errors)
    return errors


def lint_model_data(bundle):
    """Findings in the bundle data (STR-008); none when the bundle has no file."""
    path = bundle / MODEL_DATA
    if not path.is_file():
        return []
    if not (bundle / MODEL_SCHEMA).is_file():
        return [f"{MODEL_SCHEMA}: missing; fix: reinstall the standards"]
    try:
        data = load_toml(read(path))
    except ValueError as e:
        return [f"{MODEL_DATA}: not valid TOML ({e}); fix: correct the syntax"]
    errors = model_schema_errors(data, "model_data", bundle)
    if not errors:
        tasks = [t["id"] for t in data["task"]]
        errors = [(f"focus[{i}].front", f"unknown task type {t}", "use a listed one")
                  for i, f in enumerate(data["focus"]) for t in f["front"]
                  if t not in tasks]
        for table in ("task", "focus"):
            ids = [e["id"] for e in data[table]]
            errors += [(table, f"{x} listed twice", "keep one entry")
                       for x in sorted({x for x in ids if ids.count(x) > 1})]
    return [f"{MODEL_DATA}: {a}: {c}; fix: {f}" for a, c, f in errors]


def refresh_skill(bundle):
    """How a message names the skill that owns the standard beside the bundle
    data; its name is a value of the manifest (SAU-005)."""
    standard = MODEL_DATA.replace(".toml", ".md")
    for skill in load_toml(read(bundle / MANIFEST)).get("skill", []):
        if standard in skill["files"]:
            return f"the skill {skill['name']}"
    return f"the steps of {standard}"


def printable(text):
    """The text with control characters written as escapes."""
    return re.sub(r"[\x00-\x1f\x7f-\x9f]", lambda m: f"\\x{ord(m[0]):02x}", text)


def not_finite(value, at=""):
    """Key paths of numbers that are infinite or not a number (STR-003)."""
    if isinstance(value, float) and not math.isfinite(value):
        return [at]
    if isinstance(value, dict):
        return [p for k, v in value.items()
                for p in not_finite(v, f"{at}.{k}" if at else k)]
    if isinstance(value, list):
        return [p for i, v in enumerate(value) for p in not_finite(v, f"{at}[{i}]")]
    return []


def load_model_file(repo, bundle, found):
    """The content of models.toml when it fits the schema, else None."""
    path = repo / MODEL_FILE
    if not path.is_file():
        found.append("not a regular file; fix: replace it with a file, or remove "
                     "it (MRT-001)")
        return None
    if not inside(repo, path):
        found.append("resolves outside the repository; fix: replace the symlink "
                     "with a file (MRT-001)")
        return None
    if path.stat().st_size > MODEL_FILE_LIMIT:
        found.append(f"larger than {MODEL_FILE_LIMIT} bytes; fix: remove models "
                     "that are neither used nor compared (MRT-001)")
        return None
    try:
        data = load_toml(read(path))
    except (ValueError, RecursionError) as e:   # also text that is not UTF-8
        found.append(f"not valid TOML ({e}); fix: correct the syntax (MRT-001)")
        return None
    numbers = not_finite(data)
    found += [f"{a}: not a finite number; fix: write the value, or remove the "
              "entry (MRT-005)" for a in numbers]
    found += [f"{a}: {c}; fix: {f} (MRT-001)"
              for a, c, f in model_schema_errors(data, "model_file", bundle)
              if a not in numbers]
    return None if found else data


def exact(number):
    """The number as written, without binary rounding."""
    return Fraction(str(number))


def same_text(text):
    return text.strip().casefold()


class Choice:
    """models.toml and the bundle data, with the questions asked of them."""

    def __init__(self, data, rules):
        self.data, self.rules = data, rules
        self.models = data.get("model", [])
        self.by_id = {m["id"]: m for m in self.models}
        self.prices = {p["model"]: p for p in data.get("price", [])}
        self.scores = {(s["model"], s["level"], s["benchmark"]): s
                       for s in data.get("score", [])}
        self.benchmarks = data.get("benchmark", [])
        self.routes = {r["task"]: r for r in data.get("route", [])}
        self.titles = {t["id"]: t["title"] for t in rules["task"]}
        self.configs = [(m["id"], level) for m in self.models
                        if not m.get("reference") for level in m["levels"]]
        self.references = [m for m in self.models if m.get("reference")]
        self.offers = {same_text(o) for a in data.get("access", []) for o in a["offers"]}
        self.own = {same_text(a) for a in data["selection"].get("add", [])}
        self.max_age = data.get("max-age-days", rules["max_age_days"])

    def names(self, model):
        """What a selector is compared with (STR terms)."""
        return {same_text(model[k]) for k in ("id", "name", "family", "provider")}

    def usable(self, model):
        return (model["status"] != "retired" and not model.get("reference")
                and bool(self.offers & self.names(model)))

    def weights(self):
        """Task type -> weight above 0, heaviest first, then in bundle order."""
        front = next((f["front"] for f in self.rules["focus"]
                      if f["id"] == self.data["selection"]["focus"]), [])
        own = self.data["selection"].get("weights", {})
        found = {t: exact(own.get(t, self.rules["front_weight" if t in front
                                                else "other_weight"]))
                 for t in self.titles}
        return {t: found[t] for t in sorted(found, key=lambda t: -found[t])
                if found[t] > 0}
