# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""SPEC.toml fields, basis, and required sections."""

from ..foundation import SPEC_REF, SPEC_ROOT, read

KINDS = ("concept", "architecture", "feature")
SECURITY_HEADING = "## Security and data"


def has_security_section(path):
    if not path.is_file():
        return True  # reported as a missing file
    lines = read(path).splitlines()
    for i, line in enumerate(lines):
        if line.rstrip() == SECURITY_HEADING:
            for nxt in lines[i + 1:]:
                if nxt.startswith("## "):
                    return False
                if nxt.strip():
                    return True
            return False
    return False


def check_fields(v, errors):
    where, meta, slug, n = v["where"] + "/SPEC.toml", v["meta"], v["slug"], v["n"]
    version = meta.get("version")
    if meta.get("slug") != slug or not (
            isinstance(version, int) and not isinstance(version, bool)
            and version == n):
        errors.append(f"{where}: slug/version must be {slug!r}/{n} "
                      "(the directory names)")
    expected = f"{slug}@v{n - 1}" if n > 1 else None
    if meta.get("supersedes") != expected:
        errors.append(f"{where}: supersedes must be "
                      + (f"{expected!r}" if expected else "omitted for v1"))
    if v["status"] not in ("draft", "frozen"):
        errors.append(f"{where}: status must be 'draft' or 'frozen'")
    if not v["legacy"] and v["kind"] not in KINDS:
        errors.append(f"{where}: kind {meta.get('kind')!r} must be one of "
                      + ", ".join(KINDS))
    for key in ("roadmap", "issues", "decisions"):
        value = meta.get(key, [])
        if not (isinstance(value, list) and all(isinstance(x, str) for x in value)):
            errors.append(f"{where}: {key} must be a list of strings")


def check_basis(v, versions, has_arch, errors, settled=False):
    """Check `basis` against the kind rules of the specification standard.
    A settled version (frozen, or with --base frozen at base) keeps the basis
    it was frozen with: a feature on exactly one concept stays valid after
    the repository gains an architecture specification."""
    where, kind, basis = v["where"] + "/SPEC.toml", v["kind"], v["meta"].get("basis")
    if basis is None:
        errors.append(f"{where}: basis is required (a list, empty for a concept)")
        return
    if not (isinstance(basis, list) and all(isinstance(x, str) for x in basis)):
        errors.append(f"{where}: basis must be a list of '<slug>@v<N>' strings")
        return
    kinds = []
    for ref in basis:
        m = SPEC_REF.fullmatch(ref)
        target = versions.get((m.group(1), int(m.group(2)))) if m else None
        if not m:
            errors.append(f"{where}: basis entry {ref!r} is not '<slug>@v<N>'")
        elif m.group(1) == v["slug"]:
            errors.append(f"{where}: basis entry {ref!r} names its own slug")
        elif target is None:
            errors.append(f"{where}: basis entry {ref!r} does not resolve to "
                          f"an existing {SPEC_ROOT}/<slug>/v<N>")
        else:
            kinds.append((ref, target["kind"]))
            if v["status"] == "frozen" and target["status"] != "frozen":
                errors.append(f"{where}: basis entry {ref!r} is not frozen; "
                              "fix: freeze it first")
    if len(kinds) != len(basis) or kind not in KINDS:
        return
    wrong = [f"{r} is a {k}" for r, k in kinds]
    if kind == "concept" and basis:
        errors.append(f"{where}: a concept has an empty basis")
    elif kind == "architecture" and (len(kinds) > 1 or any(
            k != "concept" for _, k in kinds)):
        errors.append(f"{where}: an architecture names at most one concept "
                      f"in basis ({'; '.join(wrong)})")
    elif kind == "feature" and settled and [k for _, k in kinds] == ["concept"]:
        pass
    elif kind == "feature" and has_arch and (not kinds or any(
            k != "architecture" for _, k in kinds)):
        errors.append(f"{where}: a feature names one or more architecture "
                      "versions in basis"
                      + (f" ({'; '.join(wrong)})" if wrong else ""))
    elif kind == "feature" and not has_arch and [k for _, k in kinds] != ["concept"]:
        errors.append(f"{where}: a feature in a repository without an "
                      "architecture specification names exactly one concept "
                      "in basis" + (f" ({'; '.join(wrong)})" if wrong else ""))
