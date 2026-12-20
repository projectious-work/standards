# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Edits of README.md and bundle.toml."""
import re

from ..bundle import rel, standard_files
from ..foundation import read, split_code, strip_fences
from ..lint import BOLD_ID, RULE_ID, id_prefix, rule_prefixes
from .texts import toml_escape


def prefix_owner(bundle, prefix):
    """Where a rule-ID prefix is defined (a bundle-relative file), or None."""
    if prefix in rule_prefixes(bundle, []).values():
        return "README.md"
    for path in standard_files(bundle):
        prose, _ = split_code(strip_fences(read(path)))
        for hit in BOLD_ID.finditer(prose):
            rid = hit.group(1)
            if RULE_ID.fullmatch(rid) and id_prefix(rid) == prefix:
                return rel(bundle, path)
    return None


def insert_readme_row(text, name, prefix):
    """README text with the prefix row inserted in sorted place, or None when
    the table `| File | Prefix |` is missing (SAU-031)."""
    lines = text.splitlines(keepends=True)
    head = next((i for i, l in enumerate(lines)
                 if l.strip() == "| File | Prefix |"), None)
    if head is None:
        return None
    pos = head + 2
    while pos < len(lines) and lines[pos].lstrip().startswith("|"):
        first = lines[pos].split("|")[1].strip().replace("`", "")
        if first.encode() > name.encode():
            break
        pos += 1
    lines.insert(pos, f"| `{name}` | `{prefix}` |\n")
    return "".join(lines)


TOML_HEADER = re.compile(r"^\[\[?[^\[\]\n]+\]\]?\s*(#.*)?$")


def toml_blocks(lines):
    """[(header, first line, last content line)] of every table of a TOML
    text, trailing blank and comment lines of a table left out."""
    heads = [i for i, l in enumerate(lines) if TOML_HEADER.match(l)]
    blocks = []
    for k, i in enumerate(heads):
        end = (heads[k + 1] if k + 1 < len(heads) else len(lines)) - 1
        while end > i and (not lines[end].strip()
                           or lines[end].lstrip().startswith("#")):
            end -= 1
        blocks.append((lines[i].split("#")[0].strip(), i, end))
    return blocks


def append_to_array(lines, idx, value):
    """Append a string to the array whose key line is lines[idx]."""
    item = f'"{toml_escape(value)}"'
    m = re.match(r"^(\s*[^=]+=\s*\[)(.*?)(\s*\](\s*#.*)?)$", lines[idx])
    if m:
        inner = m.group(2)
        lines[idx] = m.group(1) + (inner + ", " if inner.strip() else "") \
            + item + m.group(3)
        return
    close = next(j for j in range(idx + 1, len(lines))
                 if lines[j].strip().startswith("]"))
    prev = lines[close - 1]
    if not prev.rstrip().endswith(","):
        lines[close - 1] = prev.rstrip() + ","
    lines.insert(close, re.match(r"\s*", prev).group(0) + item + ",")


def edit_manifest(text, kind, file_, title_, skill, on_demand):
    """The manifest text with the new standard registered, and the placement
    text of the `registered:` line (SAU-032). Other bytes stay identical."""
    lines = text.split("\n")
    blocks = toml_blocks(lines)
    if kind == "language":
        return text, "covered by languages/*.md"
    if kind == "always-on":
        new = ["[[always_on]]", f'heading = "{toml_escape(title_)}"',
               f'file = "{file_}"']
        last = [b for b in blocks if b[0] == "[[always_on]]"]
        if last:
            lines[last[-1][2] + 1:last[-1][2] + 1] = [""] + new
        else:
            first = next((b for b in blocks if b[0] == "[[skill]]"), None)
            pos = first[1] if first else len(lines)
            while pos > 0 and lines[pos - 1].lstrip().startswith("#"):
                pos -= 1
            lines[pos:pos] = new + [""]
        return "\n".join(lines), "[[always_on]]"
    if skill is not None:
        for _, start, end in (b for b in blocks if b[0] == "[[skill]]"):
            if f'name = "{toml_escape(skill)}"' in lines[start:end + 1]:
                key = next(i for i in range(start, end + 1)
                           if re.match(r"files\s*=", lines[i]))
                append_to_array(lines, key, file_)
                return "\n".join(lines), f"skill {skill}"
        new = ["[[skill]]", f'name = "{toml_escape(skill)}"',
               'description = "Draft: {{decide: description of skill '
               f'{toml_escape(skill)}, with a Not for clause}}}}"',
               f'files = ["{file_}"]']
        last = [b for b in blocks if b[0] == "[[skill]]"][-1]
        lines[last[2] + 1:last[2] + 1] = [""] + new
        return "\n".join(lines), f"skill {skill}"
    table = next((b for b in blocks if b[0] == "[on_demand]"), None)
    if table is None:
        body = text if text.endswith("\n") else text + "\n"
        return (body + f'\n[on_demand]\n"{toml_escape(on_demand)}" = '
                f'["{file_}"]\n'), f"on-demand {on_demand}"
    _, start, end = table
    key = next((i for i in range(start + 1, end + 1)
                if re.match(rf'\s*"?{re.escape(on_demand)}"?\s*=\s*\[', lines[i])),
               None)
    if key is None:
        lines.insert(start + 1, f'"{toml_escape(on_demand)}" = ["{file_}"]')
    else:
        append_to_array(lines, key, file_)
    return "\n".join(lines), f"on-demand {on_demand}"
