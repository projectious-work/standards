# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""All lints of a bundle, in order."""
import re

from ..bundle import lint_manifest
from .links import lint_links
from .rule_ids import lint_rule_ids
from .skills import lint_skill_refs, lint_skills, lint_unlisted
from .texts import lint_anchor_line, lint_briefings, lint_purpose


def lint_bundle(bundle, warnings=None, manifest=None):
    """Return (problems, defined rule IDs, retired rule IDs); append
    non-failing findings to `warnings` when it is a list. Without a
    manifest only the manifest-free checks run."""
    problems, m = [], manifest
    mapping = set()
    if m is not None:
        found, warned = lint_manifest(bundle, m)
        problems += found
        if warnings is not None:
            warnings += warned
        mapping = {g for gs in m.on_demand.values() for g in gs
                   if not re.search(r"[*?\[]", g)}
    defined, retired = lint_rule_ids(bundle, problems, warnings, mapping)
    lint_briefings(bundle, problems, m.long_briefing if m else ())
    if m is not None:
        lint_skills(bundle, problems, m)
        lint_unlisted(bundle, problems, m)
        lint_skill_refs(problems, m)
        lint_purpose(bundle, problems)
        lint_anchor_line(bundle, problems, m)
    lint_links(bundle, problems)
    return problems, defined, retired
