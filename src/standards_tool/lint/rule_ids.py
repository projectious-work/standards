# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Rule IDs: definition, prefix, uniqueness, references."""
import re

from ..bundle import rel, standard_files
from ..foundation import (
    line_of, read, section_lines, section_ranges, split_code, strip_fences,
)

RULE_ID = re.compile(r"[A-Z]{2,4}(?:-[A-Z]{1,4})?-\d{3}")
BOLD_ID = re.compile(r"\*\*([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*-\d+)\*\*")

RETIRED_LINE = re.compile(
    r"^\s*[-*]\s+[`*]*([A-Z0-9-]+)[`*]*\s*:\s*retired in v\d+\.\d+\.\d+\b")

NO_ID_SECTIONS = ("Agent briefing",)


def id_prefix(rule_id):
    return rule_id.rsplit("-", 1)[0]


def rule_prefixes(bundle, problems):
    """{bundle-relative file: prefix} from the README rule-ID table, with
    `languages/<key>.md` expanded from the table in language-guides.md."""
    prefixes, readme = {}, bundle / "README.md"
    if not readme.is_file():
        problems.append("README.md: missing; cannot read the rule-ID prefix "
                        "table; fix: restore README.md")
        return prefixes
    for _, line in section_lines(read(readme), "Rule IDs"):
        m = re.match(r"^\|\s*`([^`]+)`\s*\|\s*`([^`]+)`\s*\|", line)
        if m and "<" not in m.group(1):
            prefixes[m.group(1)] = m.group(2)
    guides = bundle / "language-guides.md"
    if guides.is_file():
        for line in read(guides).splitlines():
            m = re.match(r"^\|\s*`([a-z0-9-]+)`\s*\|.*\|\s*`(LNG-[A-Z]+)`\s*\|\s*$", line)
            if m:
                prefixes[f"languages/{m.group(1)}.md"] = m.group(2)
    return prefixes


def retired_and_former(bundle, path, text, problems):
    """Return ({retired ID: line}, {former ID}) declared in one standard."""
    retired, former = {}, set()
    for n, line in section_lines(text, "Retired rules"):
        if not line.strip():
            continue
        m = RETIRED_LINE.match(line)
        if m and RULE_ID.fullmatch(m.group(1)):
            retired[m.group(1)] = n
        elif re.match(r"^\s*[-*]\s", line):
            problems.append(f"{rel(bundle, path)}:{n}: malformed retired-rule "
                            "entry; fix: write '- <ID>: retired in vX.Y.Z; "
                            "<reason or successor ID>'")
    for _, line in section_lines(text, "Former rule IDs"):
        cells = [c.strip().strip("`*").strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and cells and cells[0] \
                and not set(cells[0]) <= set("-: ") and cells[0].lower() != "former id":
            former.add(cells[0])
    return retired, former


def lint_rule_ids(bundle, problems, warnings=None, mapping_files=()):
    """Check rule-ID definitions and references; return (defined, retired).
    Unclosed code fences are reported to `warnings` when it is a list. A
    reference to a retired ID in one of `mapping_files` is a warning."""
    prefixes = rule_prefixes(bundle, problems)
    defined, retired, former, refs, per_file = {}, {}, set(), [], {}
    retired_entries, by_prefix = [], {}
    owned = {}  # rule ID -> whether its recorded definition has the right prefix
    for path in standard_files(bundle):
        name, raw = rel(bundle, path), read(path)
        unclosed = []
        text = strip_fences(raw, unclosed)
        if warnings is not None:
            warnings += [f"{name}:{n}: code fence is never closed; the rest of "
                         "the file is ignored by the rule-ID lint; fix: close it"
                         for n in unclosed]
        prose, spans = split_code(text)
        r, f = retired_and_former(bundle, path, text, problems)
        for rid, n in r.items():
            retired.setdefault(rid, (name, n))
            retired_entries.append((name, n, rid))
        former |= f
        refs += [(name, n, s) for n, s in spans]
        quiet = [section_ranges(text).get(h) for h in NO_ID_SECTIONS]
        count = 0
        for m in BOLD_ID.finditer(prose):
            rid, n = m.group(1), line_of(prose, m.start())
            where = f"{name}:{n}"
            if not RULE_ID.fullmatch(rid):
                problems.append(f"{where}: malformed rule ID {rid}; fix: use "
                                "<PREFIX>-<NNN> with three digits")
                continue
            count += 1
            by_prefix.setdefault(id_prefix(rid), set()).add(name)
            if any(q and q[0] <= n <= q[1] for q in quiet):
                problems.append(f"{where}: rule ID {rid} in a section that "
                                "carries no IDs (agent briefing); fix: move "
                                "the rule into the body")
            want = prefixes.get(name)
            if name == "README.md":
                problems.append(f"{where}: README.md defines rule {rid}; fix: "
                                "define rules only in standards")
            elif want is None:
                problems.append(f"{where}: {name} has no rule-ID prefix; fix: "
                                "add it to the table in README.md#rule-ids")
            elif id_prefix(rid) != want:
                problems.append(f"{where}: rule ID {rid} has the wrong prefix "
                                f"for {name}; fix: use {want}-<NNN>")
            ok_prefix = want is not None and id_prefix(rid) == want
            if rid not in defined:
                defined[rid], owned[rid] = where, ok_prefix
            elif ok_prefix and not owned[rid]:
                # The earlier occurrence is the stray one: report it there.
                problems.append(f"{defined[rid]}: rule ID {rid} is already "
                                f"defined at {where}; fix: reference it as "
                                f"`{rid}` or give this rule the next free ID")
                defined[rid], owned[rid] = where, True
            else:
                problems.append(f"{where}: rule ID {rid} is already defined at "
                                f"{defined[rid]}; fix: give this rule the next "
                                "free ID")
        per_file[name] = count
    for name in sorted(prefixes):
        if not (bundle / name).is_file():
            problems.append(f"README.md: rule-ID table lists {name}, which does "
                            "not exist; fix: add the standard or remove the row")
        elif not per_file.get(name):
            problems.append(f"{name}: defines no rule IDs; fix: number its "
                            f"rules as {prefixes[name]}-001, ... "
                            "(README.md#rule-ids)")
    for rid, (name, n) in sorted(retired.items()):
        if rid in defined:
            problems.append(f"{defined[rid]}: rule ID {rid} was retired in "
                            f"{name}:{n} and is never redefined; fix: use a "
                            "new ID")
    for name, n, rid in retired_entries:
        owners = by_prefix.get(id_prefix(rid))
        if owners and name not in owners:
            problems.append(f"{name}:{n}: retired entry for {rid}, but "
                            f"{id_prefix(rid)} is owned by {sorted(owners)[0]}; "
                            "fix: move the entry there")
    known = set(prefixes.values())
    for name, n, s in refs:
        if s in former or not RULE_ID.fullmatch(s) or id_prefix(s) not in known:
            continue  # former IDs, and examples such as requirement IDs
        if s not in defined and s not in retired:
            problems.append(f"{name}:{n}: reference `{s}` is not a defined or "
                            "retired rule ID; fix: correct the ID or define it")
        elif name in mapping_files and s in retired and warnings is not None:
            warnings.append(f"{name}:{n}: maps retired rule {s}; fix: map its "
                            "successor or drop it (ISO-002)")
    return set(defined), set(retired)
