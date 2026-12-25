# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command impact."""
import json, re

from ..bundle import rel, require_manifest, standard_files
from ..foundation import (
    SPEC_ROOT, fail, finding_exit, git, line_of, read, shown, usage_error,
)
from .citations import (
    citing_rule, definitions, lines, positions, retired_line,
)

GROUPS = (("rules", "rules that cite it"),
          ("standards", "other text and data of the standards"),
          ("specifications", "newest version of each specification"),
          ("files", "other files of the repository"))
SPEC_FILE = re.compile(rf"{SPEC_ROOT}/([^/]+)/v([1-9][0-9]*)/")


def parse_impact(rest):
    """(rule ID, json) of the arguments."""
    options = [a for a in rest if a.startswith("-")]
    ids = [a for a in rest if not a.startswith("-")]
    if options not in ([], ["--json"]) or len(ids) != 1:
        usage_error(f"impact: unexpected arguments {' '.join(rest)}; expected "
                    "<rule ID> [--json]")
    return ids[0], bool(options)


def text_of(path):
    """Text of a file, or None for a link, a missing or a binary file."""
    if path.is_symlink() or not path.is_file():
        return None
    try:
        text = read(path)
    except UnicodeDecodeError:
        return None
    return None if "\0" in text else text


def bundle_texts(bundle):
    """{bundle-relative path: text}: the standards, then the data files."""
    data = [*sorted(bundle.glob("*.toml")), *sorted((bundle / "schemas").glob("*.json"))]
    texts = {rel(bundle, p): text_of(p) for p in [*standard_files(bundle), *data]}
    return {name: text for name, text in texts.items() if text is not None}


def find_rule(texts, rule):
    """(file, line, retired) of the rule; exit 1 when no standard has it."""
    retired = None
    for name, text in texts.items():
        if not name.endswith(".md"):
            continue
        for pos, rid in definitions(text):
            if rid == rule:
                return name, line_of(text, pos), False
        n = retired_line(text, rule)
        if n and not retired:
            retired = name, n, True
    if not retired:
        finding_exit([f"impact: unknown rule ID {shown(rule)}; fix: use an ID that a "
                      "standard defines or lists as retired"])
    return retired


def skills_with(bundle, m, name):
    """Names of the skills that carry the standard, in the order of the manifest."""
    carriers = [s for s, _, files in m.skills
                if name in files or any(bundle / name in bundle.glob(g)
                                        for g in m.on_demand.get(s, []))]
    return carriers + [p[0] for p in m.procedures if p[2] == name]


def repository_texts(repo, prefix, m):
    """{path: text} of the files git knows or would add, without the bundle and
    without the views that sync generates."""
    listed = git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard",
                 strip=False)
    if listed is None:
        fail(f"impact: {repo} is not a git repository; fix: run the command in one")
    views = tuple(f"{root}/skills/{s}" for root in (".agents", ".claude")
                  for s in m.skill_names())
    texts = {}
    for path in sorted(set(listed.split("\0")) - {""}):
        if path.startswith((prefix, *(f"{v}/" for v in views))) or path in views:
            continue
        text = text_of(repo / path)
        if text is None:
            continue
        if path == "AGENTS.md" and m.begin in text and m.end in text:
            start, end = text.index(m.begin), text.index(m.end)
            text = (text[:start] + re.sub(r"[^\n]", " ", text[start:end]) + text[end:])
        texts[path] = text
    return texts


def newest_versions(paths):
    newest = {}
    for path in paths:
        s = SPEC_FILE.match(path)
        if s:
            newest[s.group(1)] = max(newest.get(s.group(1), 0), int(s.group(2)))
    return newest


def collect(repo, bundle, prefix, m, rule):
    """Everything that depends on the rule, as printed with --json."""
    texts = bundle_texts(bundle)
    home, line, retired = find_rule(texts, rule)
    result = {"rule": rule, "retired": retired, "file": prefix + home, "line": line,
              "skills": skills_with(bundle, m, home),
              "always_on": home in {f for _, f in m.always_on},
              **{key: [] for key, _ in GROUPS}, "older_specifications": 0}
    for name, text in texts.items():
        defined = definitions(text) if name.endswith(".md") else []
        own, plain = {}, []
        for pos in positions(text, rule):
            n, by = line_of(text, pos), citing_rule(text, defined, pos)
            if by == rule or (name, n) == (home, line):
                continue
            if by:
                own.setdefault(by, n)
            else:
                plain.append(pos)
        result["rules"] += [{"rule": by, "file": prefix + name, "line": n}
                            for by, n in own.items()]
        result["standards"] += [{"file": prefix + name, "line": n}
                                for n in lines(text, plain)]
    files = repository_texts(repo, prefix, m)
    newest = newest_versions(files)
    for path, text in files.items():
        found = lines(text, positions(text, rule))
        spec = SPEC_FILE.match(path)
        if spec and int(spec.group(2)) < newest[spec.group(1)]:
            result["older_specifications"] += len(found)
            continue
        result["specifications" if spec else "files"] += [
            {"file": path, "line": n} for n in found]
    result["searched"] = len(texts) + len(files)
    return result


def printed(path):
    return path if path.isprintable() else shown(path)


def cmd_impact(repo, bundle, prefix, rest):
    """Print what depends on a rule."""
    rule, as_json = parse_impact(rest)
    result = collect(repo, bundle, prefix, require_manifest(bundle, prefix), rule)
    if as_json:
        print(json.dumps(result, indent=2))
        return
    state = "retired, " if result["retired"] else ""
    print(f"{rule}: {state}{result['file']}:{result['line']}")
    print("skills with this standard: " + (", ".join(result["skills"]) or "none"))
    print("in the AGENTS.md block: " + ("yes" if result["always_on"] else "no"))
    for key, title in GROUPS:
        print(f"{title}: {len(result[key])}")
        for entry in result[key]:
            by = f"{entry['rule']}  " if "rule" in entry else ""
            print(f"  {by}{printed(entry['file'])}:{entry['line']}")
    if result["older_specifications"]:
        print(f"older specification versions, not listed: {result['older_specifications']}")
    print(f"files searched: {result['searched']}")
