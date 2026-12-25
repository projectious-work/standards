# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The interface catalog: tables with the values as the file writes them."""
import json, re

from ..formats import load_toml
from .writer import escaped, escaped_lines, html_table

SPACE = re.compile(r"(?:[ \t\r\n]+|#[^\n]*)*")
BARE_KEY = re.compile(r"[A-Za-z0-9_-]+")
CATALOG_STRING = re.compile(
    r'"""(?:[^\\"]|\\.|"(?!""))*"{3,5}' r"|'''(?:[^']|'(?!''))*'{3,5}"
    r'|"(?:[^"\\\n]|\\.)*"' r"|'[^'\n]*'", re.S)


class CatalogError(ValueError):
    """The catalog has a form that this reader does not know."""


def toml_tree(text):
    """The catalog as {key: value}: a table is a dict, a list of tables a list
    of dicts, and any other value the text that the file has for it."""
    load_toml(text)   # raises ValueError for a file that is not TOML
    text = text.replace("\r\n", "\n")
    tree, pos = {}, SPACE.match(text).end()
    here = tree
    while pos < len(text):
        if text[pos] == "[":
            several = text.startswith("[[", pos)
            keys, pos = toml_keys(text, pos + 1 + several, "]")
            pos += 1 + several
            parent = enter(tree, keys[:-1])
            if several:
                parent.setdefault(keys[-1], []).append({})
            here = enter(parent, keys[-1:])
        else:
            keys, pos = toml_keys(text, pos, "=")
            start = pos + 1
            pos = value_end(text, start)
            enter(here, keys[:-1])[keys[-1]] = text[start:pos].strip()
        pos = SPACE.match(text, pos).end()
    return tree


def enter(table, keys):
    """The table below the keys; in a list of tables its last entry."""
    for key in keys:
        table = table.setdefault(key, {})
        table = table[-1] if isinstance(table, list) else table
        if not isinstance(table, dict):
            raise CatalogError(key)
    return table


def toml_keys(text, pos, end):
    """(the parts of a dotted key, position of the character that ends it)."""
    keys = []
    while True:
        pos = SPACE.match(text, pos).end()
        m = CATALOG_STRING.match(text, pos) or BARE_KEY.match(text, pos)
        if not m:
            raise CatalogError(text[pos:pos + 20])
        word = m.group()
        keys.append(next(iter(load_toml(f"{word} = 0"))))
        pos = SPACE.match(text, m.end()).end()
        if text[pos:pos + 1] == end:
            return keys, pos
        if text[pos:pos + 1] != ".":
            raise CatalogError(word)
        pos += 1


def value_end(text, pos):
    """The end of a value: the line end or comment outside all brackets."""
    depth = 0
    while pos < len(text):
        c = text[pos]
        if c in "\"'":
            m = CATALOG_STRING.match(text, pos)
            if not m:
                raise CatalogError(text[pos:pos + 20])
            pos = m.end()
            continue
        if c == "#" and depth:
            pos = SPACE.match(text, pos).end()
            continue
        if not depth and c in "#\n":
            break
        depth += (c in "[{") - (c in "]}")
        pos += 1
    return pos


def json_tree(text, level=2):
    """The same tree of a JSON catalog; a value below the second level is the
    text that the file has for it."""
    decoder, blank = json.JSONDecoder(), re.compile(r"[ \t\r\n]*")

    def members(pos, close):
        """Positions of the values between two brackets, each with its key."""
        pos = blank.match(text, pos + 1).end()
        while text[pos] != close:
            key = None
            if close == "}":
                key, pos = decoder.raw_decode(text, pos)
                pos = blank.match(text, blank.match(text, pos).end() + 1).end()
            value, end = decoder.raw_decode(text, pos)
            yield key, value, pos, end
            pos = blank.match(text, end).end()
            if text[pos] == ",":
                pos = blank.match(text, pos + 1).end()

    def table(pos, depth):
        return {key: tree_of(value, start, end, depth)
                for key, value, start, end in members(pos, "}")}

    def tree_of(value, start, end, depth):
        if depth and isinstance(value, dict):
            return table(start, depth - 1) if depth == level else text[start:end]
        if depth and isinstance(value, list) and value and \
                all(isinstance(x, dict) for x in value):
            return [table(p, depth - 1) for _, _, p, _ in members(start, "]")]
        return text[start:end]

    if not isinstance(json.loads(text), dict):
        raise CatalogError("no object")
    return table(blank.match(text).end(), level)


def catalog_html(name, text, link_ids):
    """The tables of a catalog and below them its source."""
    parser = {"toml": toml_tree, "json": json_tree}.get(name.rsplit(".", 1)[-1])
    out = []
    try:
        for key, value in (parser(text) if parser else {}).items():
            catalog_tables([key], value, link_ids, out)
    except (ValueError, RecursionError):
        out = []
    return (f"{''.join(out)}<h4>{escaped(name)}</h4>"
            f'<pre tabindex="0">{escaped_lines(text)}</pre>')


def is_list(value):
    return isinstance(value, list)


def flat(table, path=()):
    """[(dotted key, text)] of a table, without its lists of tables."""
    rows = []
    for key, value in table.items():
        if isinstance(value, dict):
            rows += flat(value, (*path, key))
        elif not is_list(value):
            rows.append((".".join((*path, key)), value))
    return rows


def lists_below(table, path):
    """[(path, entries)] of the lists of tables inside a table."""
    found = []
    for key, value in table.items():
        if is_list(value):
            found.append(((*path, key), value))
        elif isinstance(value, dict):
            found += lists_below(value, (*path, key))
    return found


def catalog_tables(path, value, link_ids, out):
    def shown_value(raw):
        lines = raw.split("\n")
        deep = min((len(k) - len(k.lstrip()) for k in lines[1:] if k.strip()), default=0)
        text = "\n".join([lines[0], *(k[deep:] for k in lines[1:])])
        return f'<code class="raw">{link_ids(text)}</code>'

    def add(rows):
        if rows:
            out.append(f"<h4>{escaped('.'.join(path))}</h4>")
            out.append(html_table(["Entry", "Content"], [(None, "", rows)], "pair"))

    if isinstance(value, dict):
        add([[escaped(k), shown_value(v)] for k, v in flat(value)])
        below = lists_below(value, path)
    elif is_list(value):
        rows, joined = [], {}
        for number, entry in enumerate(value, 1):
            fields = flat(entry)
            names = dict(fields)
            title = next((k for k in ("id", "name") if k in names), None)
            head = plain_name(names[title]) if title else str(number)
            rows.append([escaped(head), "".join(
                f'<div><b>{escaped(k)}:</b> {shown_value(v)}</div>'
                for k, v in fields if k != title)])
            for inner, entries in lists_below(entry, path):
                joined.setdefault(tuple(inner), []).extend(entries)
        add(rows)
        below = list(joined.items())
    else:
        add([[escaped(path[-1]), shown_value(value)]])
        below = []
    for inner, entries in below:
        catalog_tables(list(inner), entries, link_ids, out)


def plain_name(raw):
    """A name without its quotes."""
    return raw[1:-1] if len(raw) > 1 and raw[0] == raw[-1] and raw[0] in "\"'" else raw
