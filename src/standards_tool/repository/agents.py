# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Harness pointer files and the [agents] table."""

from ..formats import load_toml
from ..foundation import NOT_UTF8, OUTSIDE, SETTINGS, inside, read, read_inside

HARNESS_POINTERS = ("CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md",
                    ".cursorrules", ".windsurfrules", ".clinerules")


def check_harness_pointers(repo, problems):
    for name in HARNESS_POINTERS:
        path = repo / name
        if not path.is_file():
            continue
        if not inside(repo, path):
            problems.append(f"{name}: {OUTSIDE}")
            continue
        if path.resolve() == (repo / "AGENTS.md").resolve():
            continue  # a symlink to AGENTS.md is a valid pointer
        try:
            text = read(path)
        except UnicodeDecodeError:
            problems.append(f"{name}: {NOT_UTF8}")
            continue
        if "AGENTS.md" not in text:
            problems.append(f"{name}: harness pointer file does not link "
                            "AGENTS.md; fix: make it a thin pointer to "
                            "AGENTS.md with no rules of its own (ABL-029, "
                            "ABL-043)")


def check_agents_table(repo, warnings):
    path = repo / SETTINGS
    if not path.is_file():
        return  # reported by check_settings
    try:
        data = load_toml(read_inside(repo, path))
    except ValueError:
        return
    if "agents" not in data:
        warnings.append(f"{SETTINGS}: no [agents] table; fix: declare "
                        "agents.models and agents.ai_services, or report it "
                        "to the owner as an open item (ABL-015)")
