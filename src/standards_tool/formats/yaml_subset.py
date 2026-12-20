# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The YAML subset that is read without PyYAML."""
import datetime, importlib, json, re


class YamlSubsetError(ValueError):
    """Valid YAML, maybe, but outside the subset load_yaml_subset reads."""


class YamlDuplicateKeyError(ValueError):
    """A mapping repeats a key; YAML forbids it, PyYAML keeps the last."""


YAML_UNSUPPORTED = re.compile(r"^(?:[&*!|>{%@`]|\?\s|-(\s|$)|<<$|=$)")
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


def yaml_strip_comment(text):
    out, quote = [], None
    for i, ch in enumerate(text):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'" and (i == 0 or text[i - 1] in " [,:"):
            quote = ch
        elif ch == "#" and (i == 0 or text[i - 1] == " "):
            break
        out.append(ch)
    return "".join(out).rstrip()


def yaml_scalar(text, n):
    """Resolve a flow scalar or a flat flow sequence as PyYAML's safe_load
    does for the common cases (YAML 1.1 core types)."""
    s = text.strip()
    if s.startswith("["):
        if not s.endswith("]"):
            raise YamlSubsetError(f"line {n}: unterminated flow sequence")
        inner, items, cur, quote = s[1:-1], [], "", None
        for ch in inner:
            if quote:
                quote = None if ch == quote else quote
            elif ch in "\"'":
                quote = ch
            elif ch in "[]{}":
                raise YamlSubsetError(f"line {n}: nested flow collections")
            elif ch == ",":
                items.append(cur)
                cur = ""
                continue
            cur += ch
        if cur.strip() or items:
            items.append(cur)
        if any(not x.strip() for x in items):
            raise YamlSubsetError(f"line {n}: empty entry in flow sequence")
        return [yaml_scalar(x, n) for x in items]
    if s.startswith('"'):
        if len(s) < 2 or not s.endswith('"'):
            raise YamlSubsetError(f"line {n}: unterminated double-quoted string")
        try:
            return json.loads(s)
        except ValueError:
            raise YamlSubsetError(f"line {n}: unsupported escape in {s}")
    if s.startswith("'"):
        if len(s) < 2 or not s.endswith("'"):
            raise YamlSubsetError(f"line {n}: unterminated single-quoted string")
        return s[1:-1].replace("''", "'")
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


def load_yaml_subset(text):
    """Parse block mappings and sequences, flow sequences of scalars, and
    scalars; enough for roadmap.yaml without PyYAML. Raise YamlSubsetError
    for anything else, and YamlDuplicateKeyError for a repeated key."""
    lines, comments = [], set()
    for n, raw in enumerate(text.removeprefix("\ufeff").splitlines(), 1):
        body = yaml_strip_comment(raw)
        if body != raw.rstrip():
            comments.add(n)
        if not body.strip() or (not lines and body.strip() == "---"):
            continue
        indent = len(body) - len(body.lstrip(" "))
        if body[indent:indent + 1] == "\t":
            raise YamlSubsetError(f"line {n}: tab in indentation")
        if "\t" in body:
            raise YamlSubsetError(f"line {n}: tab outside indentation")
        lines.append([indent, body.strip(), n])

    def continuation(i, indent, value):
        """Fold deeper-indented plain lines into a multi-line scalar."""
        while i < len(lines) and lines[i][0] > indent:
            if any(lines[i - 1][2] <= c < lines[i][2] for c in comments):
                raise YamlSubsetError(f"line {lines[i][2]}: comment inside a "
                                      "multi-line scalar")
            value += " " + lines[i][1]
            i += 1
        return value, i

    def block(i, indent):
        if lines[i][1] == "-" or lines[i][1].startswith("- "):
            return sequence(i, indent)
        return mapping(i, indent)

    def sequence(i, indent):
        out = []
        while i < len(lines) and lines[i][0] == indent and \
                (lines[i][1] == "-" or lines[i][1].startswith("- ")):
            _, text, n = lines[i]
            rest = text[1:].lstrip(" ")
            if rest == "-" or rest.startswith("- "):
                raise YamlSubsetError(f"line {n}: nested block sequence")
            if not rest:
                i += 1
                if i < len(lines) and lines[i][0] > indent:
                    value, i = block(i, lines[i][0])
                else:
                    value = None
            elif YAML_KEY.match(rest) and not rest.startswith(("[", '"', "'")):
                lines[i] = [indent + len(text) - len(rest), rest, n]
                value, i = mapping(i, lines[i][0])
            else:
                value, i = continuation(i + 1, indent, rest)
                value = yaml_scalar(value, n)
            out.append(value)
        if i < len(lines) and lines[i][0] > indent:
            raise YamlSubsetError(f"line {lines[i][2]}: unexpected indentation")
        return out, i

    def mapping(i, indent):
        out = {}
        while i < len(lines) and lines[i][0] == indent:
            _, text, n = lines[i]
            m = YAML_KEY.match(text)
            if not m or text.startswith("- "):
                raise YamlSubsetError(f"line {n}: expected 'key: value'")
            key = yaml_scalar(m.group(1), n)
            if key in out:
                raise YamlDuplicateKeyError(f"line {n}: duplicate key {key!r}")
            i += 1
            if m.group(2) is not None and m.group(2).strip():
                value, i = continuation(i, indent, m.group(2))
                value = yaml_scalar(value, n)
            elif i < len(lines) and (lines[i][0] > indent or (
                    lines[i][0] == indent and (lines[i][1] == "-"
                                               or lines[i][1].startswith("- ")))):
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
        return load_yaml_subset(text)
    try:
        return yaml.load(text.removeprefix("\ufeff"), Loader=yaml_loader(yaml))
    except yaml.YAMLError as e:
        raise ValueError(str(e).replace("\n", " "))
