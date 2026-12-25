# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The module map modules.toml of a repository with level advanced."""
import graphlib, json

from ..formats import load_toml, validate
from ..foundation import NOT_UTF8, SETTINGS, SETTINGS_SCHEMA, inside, read, read_inside

MODULE_MAP = "modules.toml"


def modularization_level(repo):
    """The level of standards.toml; an invalid file or value is reported by
    check_settings and counts as the default here."""
    path = repo / SETTINGS
    try:
        data = load_toml(read_inside(repo, path)) if path.is_file() else {}
    except ValueError:
        return "minimal"
    table = data.get("architecture")
    return table.get("modularization", "minimal") if isinstance(table, dict) \
        else "minimal"


def check_modules(repo, bundle, problems):
    """Validate the declared module tree (ARC-073 to ARC-077). The code is
    checked by the repository's own boundary check, which is never run here."""
    if modularization_level(repo) != "advanced":
        return
    found = []
    modules = load_module_map(repo, bundle, found)
    if modules:
        check_module_paths(repo, modules, found)
        check_module_uses(modules, found)
    problems += [f"{MODULE_MAP}: {f}" for f in found]


def load_module_map(repo, bundle, found):
    """{id: entry} of a map that fits the schema, else None."""
    path = repo / MODULE_MAP
    if not path.is_file():
        found.append("missing, but architecture.modularization is advanced; fix: "
                     "add the module map, or choose minimal (ARC-077)")
        return None
    if not inside(repo, path):
        found.append("resolves outside the repository; fix: replace the symlink "
                     "with a file (ARC-077)")
        return None
    try:
        data = load_toml(read(path))
    except UnicodeDecodeError:
        found.append(NOT_UTF8)
        return None
    except ValueError as e:
        found.append(f"not valid TOML ({e}); fix: correct the syntax (ARC-077)")
        return None
    schema = json.loads(read(bundle / SETTINGS_SCHEMA))
    errors = []
    validate(data, schema["$defs"]["module_map"], schema, [], errors)
    found += [f"{a}: {c}; fix: {f} (ARC-077)" for a, c, f in errors]
    if errors:
        return None
    modules = {}
    for entry in data["module"]:
        if entry["id"] in modules:
            found.append(f"{entry['id']}: declared twice; fix: keep one entry per "
                         "module (ARC-077)")
        modules.setdefault(entry["id"], entry)
    return modules


def module_parent(name):
    return name.rpartition("/")[0]


def below(path, other):
    """True when `path` is `other` or lies inside it."""
    return path == other or other in path.parents


def check_module_paths(repo, modules, found):
    places = {}
    for name, entry in modules.items():
        place = (repo / entry["path"]).resolve()
        if not inside(repo, repo / entry["path"]):
            found.append(f"{name}: path {entry['path']} resolves outside the "
                         "repository; fix: name a path inside it (ARC-077)")
            continue
        if not place.exists():
            found.append(f"{name}: path {entry['path']} does not exist; fix: "
                         "correct the path (ARC-077)")
            continue
        for other, where in places.items():
            if module_parent(other) == module_parent(name) and \
                    (below(place, where) or below(where, place)):
                found.append(f"{name}: path {entry['path']} overlaps the path of "
                             f"{other}; fix: give each module its own files "
                             "(ARC-073)")
                break
        places[name] = place
        for api in entry["api"]:
            file = (repo / api).resolve()
            if not below(file, place):
                found.append(f"{name}: api {api} is not in the module's path; fix: "
                             "name a file of the module (ARC-073)")
            elif not file.exists():
                found.append(f"{name}: api {api} does not exist; fix: correct the "
                             "path (ARC-077)")
    for name in modules:
        parent = module_parent(name)
        if parent and parent not in modules:
            found.append(f"{name}: parent {parent} is not declared; fix: add an "
                         "entry for it (ARC-073)")
        elif name in places and parent in places and \
                places[parent] not in places[name].parents:
            found.append(f"{name}: path {modules[name]['path']} is not below the "
                         f"path of {parent}; fix: move the module below its parent "
                         "(ARC-073)")


def check_module_uses(modules, found):
    graphs = {}     # parent: {sibling: siblings it depends on}
    for name, entry in modules.items():
        for used in entry.get("uses", []):
            if used not in modules:
                found.append(f"{name}: uses {used}, which is not declared; fix: "
                             "correct the id or add the module (ARC-077)")
                continue
            if f"{name}/".startswith(f"{used}/") or f"{used}/".startswith(f"{name}/"):
                found.append(f"{name}: uses {used}, which is in its own tree; fix: "
                             "remove it, and move what a submodule needs from its "
                             "parent to a sibling (ARC-074)")
                continue
            mine, theirs = name.split("/"), used.split("/")
            same = next(i for i, (a, b) in enumerate(zip(mine, theirs)) if a != b)
            if len(theirs) > same + 1:
                found.append(f"{name}: uses {used}, which is private; fix: use the "
                             f"public API of {'/'.join(theirs[:same + 1])} (ARC-073)")
                continue
            level = graphs.setdefault(module_parent(used), {})
            level.setdefault("/".join(mine[:same + 1]), set()).add(used)
    for parent in sorted(graphs):
        graph = {k: sorted(v) for k, v in sorted(graphs[parent].items())}
        try:
            graphlib.TopologicalSorter(graph).prepare()
        except graphlib.CycleError as e:
            ring = e.args[1][:-1][::-1]     # graphlib lists a module after its user
            first = ring.index(min(ring))
            ring = ring[first:] + ring[:first + 1]
            found.append(f"modules use each other in a cycle: {' -> '.join(ring)}; "
                         "fix: move the shared part to a module below both (ARC-074)")
