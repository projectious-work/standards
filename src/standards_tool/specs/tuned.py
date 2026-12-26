# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The file values.toml: texts and numbers that the reader of the page can set."""
import re
from decimal import Decimal
from fractions import Fraction

from ..formats import load_toml
from .rulebook import answers_of, present_parts
from .versions import version_files

VALUES = "values.toml"
VALUES_BYTES = 100000
VALUE_ID = re.compile(r"[a-z][a-z0-9-]{0,39}")
CONTROLS = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]")   # line breaks included
IN_BRACES = re.compile(r"\{([\w-]+)\}")
SAFE_NUMBER = 2 ** 53   # above it a browser cannot hold every whole number
PLACES = 15             # after the decimal point
VALUE_FIELDS = {"text": ("longest",), "number": ("least", "most", "step")}


def number_text(number):
    """A number without an exponent and without zeros at its end."""
    text = format(Decimal(str(number)), "f")
    text = text.rstrip("0").rstrip(".") if "." in text else text
    return "0" if text in ("-0", "") else text


def example_text(text, values, fill):
    """The text with every {id} put in in one pass, then every {word}."""
    for words in (values, fill):
        text = IN_BRACES.sub(lambda m, w=words: w.get(m.group(1), m.group()), text)
    return text


def tuned_text(vdir):
    """The text of the file, or None when it is not there or cannot be read."""
    path = vdir / VALUES
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > VALUES_BYTES:
            return None
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def tuned_data(text):
    """The content of a file without problems, or None."""
    try:
        data = load_toml(text) if text is not None else None
    except (ValueError, TypeError):
        return None
    return data if data is not None and not any(tuned_problems(data)) else None


def value_ids(vdir):
    try:
        data = load_toml(tuned_text(vdir) or "")
    except (ValueError, TypeError):
        return []
    found = data.get("value")
    return [e["id"] for e in found if isinstance(e, dict) and isinstance(e.get("id"), str)] \
        if isinstance(found, list) else []


def is_text(text):
    """A text without control characters; it may have several lines."""
    return isinstance(text, str) and not CONTROLS.search(text.replace("\n", ""))


def is_line(text, longest):
    return isinstance(text, str) and bool(text.strip()) and not CONTROLS.search(text) and \
        len(text) <= longest


def browser_length(text):
    """The length as a browser counts it for an input."""
    return len(text.encode("utf-16-le", "surrogatepass")) // 2


def is_number(value):
    return type(value) in (int, float) and abs(value) <= SAFE_NUMBER and \
        Decimal(str(value)).as_tuple().exponent >= -PLACES


def value_form(field, x):
    """Whether a field of a value has the form that it needs, apart from start."""
    if field in ("least", "most", "step"):
        return is_number(x) and (field != "step" or x > 0)
    if field == "id":
        return isinstance(x, str) and bool(VALUE_ID.fullmatch(x))
    if field == "longest":
        return type(x) is int and 1 <= x <= 300
    return x in ("text", "number") if field == "kind" else \
        is_line(x, {"name": 60, "hint": 120, "unit": 20}[field])


def start_problem(value):
    start, number = value["start"], value["kind"] == "number"
    if number and not is_number(start) or not number and not (
            isinstance(start, str) and not CONTROLS.search(start)):
        return "field 'start' has the wrong form"
    if not number:
        return None if browser_length(start) <= value["longest"] else "start lies outside its limits"
    least, most, step, start = (Fraction(str(value[f])) for f in
                                ("least", "most", "step", "start"))
    if least >= most:
        return "field 'most' has the wrong form"
    return None if least <= start <= most and (start - least) % step == 0 else \
        "start lies outside its limits"


def value_causes(value):
    own = VALUE_FIELDS.get(value.get("kind"), ()) if isinstance(value.get("kind"), str) else ()
    needed = ("id", "name", "kind", "start", *own)
    known = (*needed, "hint", *(("unit",) if value.get("kind") == "number" else ()))
    causes = [f"unknown field '{f}'" for f in value if f not in known] if own else []
    causes += [f"field '{f}' is missing" for f in needed if f not in value]
    causes += [f"field '{f}' has the wrong form" for f in known
               if f in value and f != "start" and not value_form(f, value[f])]
    problem = start_problem(value) if not causes else None
    return [*causes, problem] if problem else causes


def example_causes(example, ids):
    fill = example.get("fill", {})
    causes = [f"unknown field '{f}'" for f in example if f not in ("name", "text", "fill")]
    causes += [f"field '{f}' is missing" for f in ("name", "text") if f not in example]
    text = example.get("text", "-")
    wrong = {"name": not is_line(example.get("name", "-"), 60),
             "text": not is_text(text) or not text.strip() or len(text) > 300}
    causes += [f"field '{f}' has the wrong form" for f, bad in wrong.items() if bad]
    if not isinstance(fill, dict) or not all(
            VALUE_ID.fullmatch(k) and is_text(x)
            for k, x in fill.items()):
        return [*causes, "field 'fill' has the wrong form"]
    causes += [f"word '{word}' is the id of a value" for word in fill if word in ids]
    if isinstance(example.get("text"), str):
        causes += [f"'{{{x}}}' is unknown" for x in dict.fromkeys(
            IN_BRACES.findall(example["text"])) if x not in ids and x not in fill]
    return causes


def tuned_problems(data):
    if type(data.get("schema")) is not int or data["schema"] != 1:
        yield "schema is not 1"
    yield from (f"unknown field '{f}'" for f in data if f not in ("schema", "value", "example"))
    lists = {}
    for sort in ("value", "example"):
        found = data.get(sort, [])
        found = found if isinstance(found, list) and all(isinstance(e, dict) for e in found) \
            else []
        lists[sort] = found
        if not 1 <= len(found) <= 8:
            yield f"{len(found)} {sort}s, one to eight are needed"
    ids = [e.get("id") for e in lists["value"]]
    for n, value in enumerate(lists["value"], 1):
        twice = [f"id '{ids[n - 1]}' is there twice"] if ids[n - 1] in ids[:n - 1] else []
        yield from (f"value {n}: {cause}" for cause in value_causes(value) + twice)
    used = set()
    for n, example in enumerate(lists["example"], 1):
        yield from (f"example {n}: {cause}" for cause in example_causes(example, ids))
        used |= set(IN_BRACES.findall(str(example.get("text", ""))))
    yield from (f"value '{x}' occurs in no example" for x in ids
                if isinstance(x, str) and x not in used)


def values_file_problems(vdir):
    path = vdir / VALUES
    if path.is_symlink():
        return ["the file is a link"]
    if VALUES not in version_files(vdir):
        return ["the file is missing, because question 'tuning' is answered with yes"]
    size = path.stat().st_size
    if size > VALUES_BYTES:
        return [f"the file has {size} bytes, limit {VALUES_BYTES}"]
    text = tuned_text(vdir)
    if text is None:
        return ["the file is not readable as UTF-8"]
    try:
        return list(dict.fromkeys(tuned_problems(load_toml(text))))
    except (ValueError, TypeError):
        return ["not valid TOML"]


def check_values(v, book, errors):
    """Check the file if the part tuner is there. Without an answer to its question the
    file has no effect; with a no it must not be there."""
    path, found = v["dir"] / VALUES, []
    if "tuner" in present_parts(book, v["meta"]):
        found = values_file_problems(v["dir"])
    elif "tuning" in book["questions"] and "tuning" in answers_of(v["meta"]) and \
            (path.is_file() or path.is_symlink()):
        found = ["the file is there, but question 'tuning' is answered with no"]
    errors += [f"{v['where']}/{VALUES}: {p}; fix: correct the file (SPL-072)" for p in found]
