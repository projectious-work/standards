# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The YAML subset that is read without PyYAML."""
import datetime, importlib, json, re


class YamlSubsetError(ValueError):
    """Valid YAML, maybe, but outside the subset load_yaml_subset reads."""


class YamlDuplicateKeyError(ValueError):
    """A mapping repeats a key; YAML forbids it, PyYAML keeps the last."""


YAML_UNSUPPORTED = re.compile(r"^(?:[&*!|>{%@`,\]}]|[?-](\s|$)|<<$|=$)")
YAML_KEY = re.compile(r"""^("[^"]*"|'[^']*'|[^\s"'#\[\]{},&*!|>%@`-][^:#]*?|-[^\s:#][^:#]*?) *:(?: +(.*)|)$""")

# Implicit YAML 1.1 types as PyYAML's resolver matches them. The subset
# resolves the plain forms below and rejects the rest, so it never returns
# a value that differs from yaml.safe_load.
YAML_BOOL = {"yes": True, "Yes": True, "YES": True, "no": False, "No": False,
             "NO": False, "true": True, "True": True, "TRUE": True,
             "false": False, "False": False, "FALSE": False, "on": True,
             "On": True, "ON": True, "off": False, "Off": False, "OFF": False}

YAML11_INT = re.compile(r"[-+]?0b[0-1_]+|[-+]?0[0-7_]+|[-+]?(?:0|[1-9][0-9_]*)"
                        r"|[-+]?0x[0-9a-fA-F_]+|[-+]?[1-9][0-9_]*(?::[0-5]?[0-9])+")

YAML11_FLOAT = re.compile(
    r"[-+]?(?:[0-9][0-9_]*)\.[0-9_]*(?:[eE][-+][0-9]+)?"
    r"|\.[0-9][0-9_]*(?:[eE][-+][0-9]+)?"
    r"|[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*"
    r"|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN)")

YAML11_TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
    r"|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}(?:[Tt]|[ \t]+)[0-9]{1,2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]*)?(?:[ \t]*(?:Z|[-+][0-9]{1,2}(?::[0-9]{2})?))?")


# Characters PyYAML rejects, plus the rare line breaks and the inner byte
# order marks that only YAML treats specially.
YAML_BAD_CHAR = re.compile("[^\t\n\x20-\x7e\xa0-\u2027\u202a-\ud7ff"
                           "\ue000-\ufefe\uff00-\ufffd\U00010000-\U0010ffff]")
YAML_QUOTED = re.compile(r"""'(?:[^']|'')*'|"(?:[^"\\]|\\.)*\"""", re.DOTALL)
YAML_FLOW_PLAIN = re.compile(r"[^,\[\]{}]*")
YAML_SPACE = re.compile(r"[ \n]*")
# What may follow a value: blank lines and comments.
YAML_REST = re.compile(r"(?:[ \n]|(?<=[ \n])#[^\n]*(?![^\n]))*")


def yaml_fold(text):
    """Join the lines of a flow scalar: a line break becomes a space, and
    each blank line a newline."""
    return re.sub(r" *\n[ \n]*",
                  lambda m: "\n" * (m.group().count("\n") - 1) or " ", text)


def yaml_quoted(text, n):
    """Resolve a quoted scalar, given with its quotes."""
    if "\t" in text:
        raise YamlSubsetError(f"line {n}: tab outside indentation")
    body = yaml_fold(text[1:-1])
    if text[0] == "'":
        return body.replace("''", "'")
    # JSON joins surrogate pairs, PyYAML does not.
    if not re.search(r"\\u[dD][89a-fA-F]", body):
        try:
            return json.loads(f'"{body}"', strict=False)
        except ValueError:
            pass
    raise YamlSubsetError(f"line {n}: unsupported escape in {text}")


def yaml_plain(s, n):
    """Resolve a plain scalar as PyYAML's safe_load does for the common
    cases (YAML 1.1 core types)."""
    if "\t" in s:
        raise YamlSubsetError(f"line {n}: tab outside indentation")
    if YAML_UNSUPPORTED.match(s) or re.search(r":(\s|$)", s):
        raise YamlSubsetError(f"line {n}: unsupported YAML syntax {s[:20]!r}")
    if s in ("", "~", "null", "Null", "NULL"):
        return None
    if s in YAML_BOOL:
        return YAML_BOOL[s]
    if YAML11_INT.fullmatch(s):
        if re.fullmatch(r"[-+]?(0|[1-9][0-9]*)", s):
            return int(s)
    elif YAML11_FLOAT.fullmatch(s):
        if re.fullmatch(r"[-+]?([0-9]+\.[0-9]*|\.[0-9]+)([eE][-+][0-9]+)?", s):
            return float(s)
    elif YAML11_TIMESTAMP.fullmatch(s):
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
            try:
                return datetime.date.fromisoformat(s)
            except ValueError:
                pass
    else:
        return s
    raise YamlSubsetError(f"line {n}: {s!r} is a YAML 1.1 number, date, or "
                          "time form the subset does not resolve; quote it "
                          "if it is a string")


def yaml_flow_sequence(text, n):
    """Read the flat flow sequence that text starts with. Return its items
    and the position after it."""
    items, pos = [], YAML_SPACE.match(text, 1).end()
    if text[pos:pos + 1] == "]":
        return items, pos + 1
    while True:
        quoted = YAML_QUOTED.match(text, pos)
        if quoted:
            items.append(yaml_quoted(quoted.group(), n))
            pos = YAML_SPACE.match(text, quoted.end()).end()
        else:
            m = YAML_FLOW_PLAIN.match(text, pos)
            item, pos = m.group().rstrip(" \n"), m.end()
            if not item:
                raise YamlSubsetError(f"line {n}: empty entry or nested "
                                      "collection in flow sequence")
            # PyYAML rejects every "?" in a plain item.
            if item[0] in "\"':#" or re.search(r"\?|[ \n]#", item):
                raise YamlSubsetError(f"line {n}: unsupported syntax in flow "
                                      f"sequence: {item[:20]!r}")
            items.append(yaml_plain(yaml_fold(item), n))
        end = text[pos:pos + 1]
        if end not in (",", "]"):
            raise YamlSubsetError(f"line {n}: expected ',' or ']' in flow "
                                  "sequence")
        pos = YAML_SPACE.match(text, pos + 1).end() if end == "," else pos + 1
        if end == "]":
            return items, pos


def yaml_value(text, n):
    """Resolve the text after 'key: ' or '- ', with its continuation lines:
    a scalar or a flat flow sequence, then only comments."""
    if text[0] == "[":
        value, pos = yaml_flow_sequence(text, n)
    elif text[0] in "\"'":
        m = YAML_QUOTED.match(text)
        if not m:
            raise YamlSubsetError(f"line {n}: unterminated quoted string")
        value, pos = yaml_quoted(m.group(), n), m.end()
    else:
        # A plain scalar ends at the first comment; quotes in it are text.
        pos = re.search(r"[ \n]+#|[ \n]*\Z", text).start()
        value = yaml_plain(yaml_fold(text[:pos]), n)
    if not YAML_REST.fullmatch(text, pos):
        raise YamlSubsetError(f"line {n}: unexpected text after the value, or "
                              "a comment inside a multi-line scalar")
    return value


def load_yaml_subset(text):
    """Parse block mappings and sequences, flow sequences of scalars, and
    scalars; enough for roadmap.yaml without PyYAML. Raise YamlSubsetError
    for anything else, and YamlDuplicateKeyError for a repeated key."""
    source = text.removeprefix("\ufeff").replace("\r\n", "\n")
    bad = YAML_BAD_CHAR.search(source)
    if bad:
        raise YamlSubsetError(f"line {source.count(chr(10), 0, bad.start()) + 1}"
                              f": unsupported character {bad.group()!r}")
    raw = source.split("\n")
    lines, started = [], False
    for n, line in enumerate(raw, 1):
        body = line.strip(" ")
        if not body or body[0] == "#":
            continue
        if re.match(r"(---|\.\.\.)([ \t]|$)", line):
            if started or lines or not re.fullmatch(r"--- *( #.*)?", line):
                raise YamlSubsetError(f"line {n}: unsupported document marker")
            started = True
            continue
        lines.append([len(line) - len(line.lstrip(" ")), body, n])

    def empty(rest):
        return not rest or rest[0] == "#"

    def item(text):
        return text == "-" or text.startswith("- ")

    def scalar(i, indent, rest):
        """Read a value that starts with rest on line i and goes on over the
        deeper-indented lines."""
        n = end = lines[i][2]
        while end < len(raw):
            body = raw[end].lstrip(" ")
            if body and len(raw[end]) - len(body) <= indent:
                break
            end += 1
        value = yaml_value("\n".join([rest, *raw[n:end]]), n)
        while i < len(lines) and lines[i][2] <= end:
            i += 1
        return value, i

    def block(i, indent):
        if item(lines[i][1]):
            return sequence(i, indent)
        return mapping(i, indent)

    def sequence(i, indent):
        out = []
        while i < len(lines) and lines[i][0] == indent and item(lines[i][1]):
            _, text, n = lines[i]
            rest = text[1:].lstrip(" ")
            if item(rest):
                raise YamlSubsetError(f"line {n}: nested block sequence")
            if empty(rest):
                i += 1
                if i < len(lines) and lines[i][0] > indent:
                    value, i = block(i, lines[i][0])
                else:
                    value = None
            elif YAML_KEY.match(rest) and rest[0] not in "\"'":
                lines[i] = [indent + len(text) - len(rest), rest, n]
                value, i = mapping(i, lines[i][0])
            else:
                value, i = scalar(i, indent, rest)
            out.append(value)
        if i < len(lines) and lines[i][0] > indent:
            raise YamlSubsetError(f"line {lines[i][2]}: unexpected indentation")
        return out, i

    def mapping(i, indent):
        out = {}
        while i < len(lines) and lines[i][0] == indent:
            _, text, n = lines[i]
            m = YAML_KEY.match(text)
            if not m or item(text):
                raise YamlSubsetError(f"line {n}: expected 'key: value'")
            key = m.group(1)
            key = (yaml_quoted if key[0] in "\"'" else yaml_plain)(key, n)
            if key in out:
                raise YamlDuplicateKeyError(f"line {n}: duplicate key {key!r}")
            if not empty(m.group(2)):
                value, i = scalar(i, indent, m.group(2))
            else:
                i += 1
                if i < len(lines) and (lines[i][0] > indent or (
                        lines[i][0] == indent and item(lines[i][1]))):
                    value, i = block(i, lines[i][0])
                else:
                    value = None
            out[key] = value
        if i < len(lines) and lines[i][0] > indent:
            raise YamlSubsetError(f"line {lines[i][2]}: unexpected indentation")
        return out, i

    if not lines:
        return None
    value, i = block(0, lines[0][0])
    if i < len(lines):
        raise YamlSubsetError(f"line {lines[i][2]}: unexpected content")
    return value


def yaml_loader(yaml):
    """A SafeLoader that rejects duplicate mapping keys."""
    class Loader(yaml.SafeLoader):
        pass

    def mapping(loader, node):
        seen = set()
        for key_node, _ in node.value:
            if key_node.tag == "tag:yaml.org,2002:merge":
                continue
            key = loader.construct_object(key_node, deep=True)
            try:
                if key in seen:
                    raise YamlDuplicateKeyError(
                        f"line {key_node.start_mark.line + 1}: duplicate key "
                        f"{key!r}")
                seen.add(key)
            except TypeError:
                pass  # unhashable key: construct_mapping reports it
        return (yield from yaml.SafeLoader.construct_yaml_map(loader, node))

    Loader.add_constructor("tag:yaml.org,2002:map", mapping)
    return Loader


def load_yaml(text, subset=False):
    """PyYAML's safe_load, rejecting duplicate keys, when installed (and
    subset is false), else the stdlib subset parser."""
    try:
        if subset:
            raise ImportError
        # Optional third-party parser, loaded by name so that the script
        # itself imports only the standard library (SAU-002).
        yaml = importlib.import_module("yaml")
    except ImportError:
        yaml = None
    try:
        if yaml is None:
            return load_yaml_subset(text)
        return yaml.load(text.removeprefix("\ufeff"), Loader=yaml_loader(yaml))
    except RecursionError:
        raise ValueError("the YAML is nested too deeply") from None
    except (yaml.YAMLError if yaml else ()) as e:  # noqa: B030 - PyYAML is optional
        raise ValueError(str(e).replace("\n", " ")) from e
