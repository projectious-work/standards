# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""All repository checks, in order."""

from ..models import check_models
from ..theme import check_theme
from .agents import check_agents_table, check_harness_pointers
from .design import check_design
from .flags import check_flags
from .modules import check_modules
from .roadmap import check_roadmap
from .todos import check_todos

WORKFLOWS = ".github/workflows"


def check_workflows(repo, problems):
    d = repo / WORKFLOWS
    if d.exists() or d.is_symlink():
        problems.append(f"{WORKFLOWS}/: exists; the company has no CI and "
                        "workflow files are prohibited; fix: remove the "
                        "directory and run the gates locally (VER-002)")


def generated_paths(repo, m):
    """Generated skill directories and links, relative to repo."""
    return [f"{base}/{s}" for s in m.skill_names()
            for base in (".agents/skills", ".claude/skills")]


def check_repository(repo, bundle, exclude, m):
    """Deterministic repository checks; return (problems, warnings)."""
    problems, warnings = [], []
    check_workflows(repo, problems)
    check_roadmap(repo, bundle, problems, warnings)
    check_harness_pointers(repo, problems)
    check_agents_table(repo, warnings)
    check_design(repo, problems, warnings)
    check_modules(repo, bundle, problems)
    check_flags(repo, bundle, problems, warnings)
    check_models(repo, bundle, problems, warnings)
    check_theme(repo, bundle, problems)
    check_todos(repo, list(exclude) + generated_paths(repo, m), warnings)
    return problems, warnings
