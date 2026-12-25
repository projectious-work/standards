# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""TOML loading and JSON Schema validation with fixable messages."""
import datetime, re, sys

from ..foundation import SETTINGS_SCHEMA, fail

JSON_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool,
              "null": type(None)}


def load_toml(text):
    try:
        import tomllib
    except ImportError:
        fail(f"reading TOML needs Python 3.11 or later (tomllib), but this is "
             f"Python {sys.version.split()[0]}; fix: run the command with "
             "python3.11 or newer")
    try:
        return tomllib.loads(text.removeprefix("\ufeff"))
    except RecursionError:
        raise ValueError("nested too deeply") from None


def json_eq(a, b):
    """Equality as JSON Schema defines it: booleans never equal numbers,
    1 equals 1.0, and arrays and objects compare element-wise."""
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    num = (int, float)
    if isinstance(a, num) and isinstance(b, num):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(json_eq, a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(json_eq(a[k], b[k]) for k in a)
    return type(a) is type(b) and a == b


def json_pattern(pattern):
    """ECMA-262 '$' never matches before a trailing newline; Python's does."""
    if pattern.endswith("$") and not pattern.endswith("\\$"):
        return pattern[:-1] + r"\Z"
    return pattern


def schema_name(root):
    """Bundle-relative path of a schema, from its $id."""
    sid = root.get("$id", "")
    return f"schemas/{sid.rsplit('/', 1)[-1]}" if sid else SETTINGS_SCHEMA


def type_ok(value, kind):
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, JSON_TYPES[kind])


def key_path(path):
    return "".join(p if p.startswith("[") else f".{p}" for p in path).lstrip(".") \
        or "(top level)"


def describe_if(schema, negate=False):
    verb = "is not" if negate else "is"
    props = schema.get("properties", {}).items()
    conds = [f"{k} {verb} {v['const']!r}" for k, v in props if "const" in v]
    conds += [f"{k} {verb} one of {', '.join(map(repr, v['enum']))}"
              for k, v in props if "enum" in v]
    joiner = " or " if negate else " and "
    return joiner.join(conds) or ("the condition fails" if negate
                                  else "the condition holds")


SCHEMA_KEYWORDS = {
    # validated
    "$ref", "type", "const", "enum", "minLength", "maxLength", "pattern", "format",
    "minimum", "maximum", "minItems", "uniqueItems", "items", "required",
    "properties", "additionalProperties", "allOf", "if", "then", "else", "not",
    # annotations only
    "$schema", "$id", "$defs", "$comment", "title", "description", "default",
    "examples", "x-rule",
}


def check_schema_keywords(schema, at="(schema root)"):
    """Fail on any keyword validate() does not support, anywhere in the
    schema, not only in the branches a particular file reaches."""
    if not isinstance(schema, dict):
        return
    unknown = set(schema) - SCHEMA_KEYWORDS
    if unknown:
        fail(f"schema: unsupported keyword(s) {', '.join(sorted(unknown))} at "
             f"{at}; fix: extend validate() in standards.py or use the "
             "supported subset")
    for key in ("properties", "$defs"):
        for name, sub in schema.get(key, {}).items():
            check_schema_keywords(sub, f"{at}/{key}/{name}")
    for key in ("items", "additionalProperties", "if", "then", "else", "not"):
        if isinstance(schema.get(key), dict):
            check_schema_keywords(schema[key], f"{at}/{key}")
    for i, sub in enumerate(schema.get("allOf", [])):
        check_schema_keywords(sub, f"{at}/allOf/{i}")


def rule_note(schema):
    """The schema's own wording of its rule (x-rule), appended to a cause."""
    return f": {schema['x-rule']}" if "x-rule" in schema else ""


def validate(value, schema, root, path, errors):
    """Append (key path, cause, fix) for every violation of a JSON Schema
    subset: exactly the keywords repository-settings-v1 uses."""
    at = key_path(path)
    unknown = set(schema) - SCHEMA_KEYWORDS
    if unknown:
        fail(f"schema: unsupported keyword(s) {', '.join(sorted(unknown))} at "
             f"{at}; fix: extend validate() in standards.py or use the "
             "supported subset")
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            fail(f"schema: unsupported $ref {ref}; fix: use #/$defs/<name>")
        validate(value, root["$defs"][ref[len("#/$defs/"):]], root, path, errors)
    kinds = schema.get("type", [])
    kinds = kinds if isinstance(kinds, list) else [kinds]
    if kinds and not any(type_ok(value, k) for k in kinds):
        kind = " or ".join(kinds)
        article = "an" if kind[0] in "aeiou" else "a"
        fix = f"use {article} {kind}"
        if "string" in kinds and isinstance(value, datetime.date):
            fix = f"quote it: \"{value}\""
        elif "string" in kinds and type_ok(value, "number"):
            fix = (f"quote it as written, for example \"{value}\"; YAML "
                   f"reads an unquoted {value} as a number")
        errors.append((at, f"{value!r} is not {article} {kind}"
                       + (f": must be {article} {kind}" if "x-rule" in schema
                          else ""), fix))
        return
    if "const" in schema and not json_eq(value, schema["const"]):
        errors.append((at, f"{value!r} is not {schema['const']!r}"
                       + rule_note(schema),
                       f"set it to {schema['const']!r}"))
    if "enum" in schema and not any(json_eq(value, e) for e in schema["enum"]):
        errors.append((at, f"{value!r} is not allowed",
                       "use one of " + ", ".join(map(repr, schema["enum"]))))
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append((at, "is too short" + rule_note(schema),
                           f"use at least {schema['minLength']} character(s)"))
        if len(value) > schema.get("maxLength", len(value)):
            errors.append((at, f"is too long ({len(value)} characters)"
                           + rule_note(schema),
                           f"use at most {schema['maxLength']} characters"))
        if "pattern" in schema and not re.search(json_pattern(schema["pattern"]),
                                                 value):
            errors.append((at, f"{value!r} does not match {schema['pattern']}"
                           + rule_note(schema),
                           "correct the value"))
        if schema.get("format") == "date":
            try:
                ok = bool(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value)) and \
                    datetime.date.fromisoformat(value)
            except ValueError:
                ok = False
            if not ok:
                errors.append((at, f"{value!r} is not a date",
                               "use YYYY-MM-DD"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append((at, f"{value} is below {schema['minimum']}"
                           + rule_note(schema),
                           f"use at least {schema['minimum']}"))
        if "maximum" in schema and value > schema["maximum"]:
            errors.append((at, f"{value} is above {schema['maximum']}",
                           f"use at most {schema['maximum']}"))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append((at, "has too few items" + rule_note(schema),
                           f"list at least {schema['minItems']} item(s)"))
        if schema.get("uniqueItems"):
            seen = []
            for item in value:
                if any(json_eq(item, s) for s in seen):
                    errors.append((at, f"{item!r} is listed twice",
                                   "remove the duplicate"))
                seen.append(item)
        if "items" in schema:
            for i, item in enumerate(value):
                validate(item, schema["items"], root, path + [f"[{i}]"], errors)
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append((at, f"missing required key {key!r}",
                               f"add {key} (see {schema_name(root)})"))
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key in props:
                validate(item, props[key], root, path + [key], errors)
            elif extra is False:
                errors.append((key_path(path + [key]), "unknown key",
                               "remove it or correct its spelling; allowed: "
                               + ", ".join(props)))
            elif isinstance(extra, dict):
                validate(item, extra, root, path + [key], errors)
    for sub in schema.get("allOf", []):
        validate(value, sub, root, path, errors)
    if "if" in schema:
        probe = []
        validate(value, schema["if"], root, path, probe)
        branch, cond = (("then", describe_if(schema["if"])) if not probe
                        else ("else", describe_if(schema["if"], negate=True)))
        if branch in schema:
            found = []
            validate(value, schema[branch], root, path, found)
            errors += [(a, f"{c} (because {cond})", f) for a, c, f in found]
    if "not" in schema:
        probe = []
        validate(value, schema["not"], root, path, probe)
        if not probe:
            keys = schema["not"].get("required")
            cause = (f"must not set {', '.join(keys)}" if keys
                     else "matches a forbidden form")
            errors.append((at, cause, "remove it"))
