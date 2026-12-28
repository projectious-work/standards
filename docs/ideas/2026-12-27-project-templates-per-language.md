---
title: New projects start from a template for their language
status: adopted
recorded: 2026-12-27
source: owner's request
roadmap: RM-69
---

## Problem or opportunity

The language guides already name the tools (for Python, uv, Ruff, mypy or Pyright, and
pytest) and a short list of libraries (`LNG-002` to `LNG-004`). Three things are missing:

- **A start:** a new repository copies its configuration by hand from the guide
  (`LNG-009`). Only MCP servers in Python have a template (RM-35).
- **Libraries by topic:** the lists are flat and short. They do not answer "which library
  for dates, for command lines, for HTTP?" for each topic.
- **Languages:** there is no guide for C++, assembly, or HTML and CSS.

## Proposal

- **Template per language:** directory layout, tool configuration, pinned versions, one
  small working example with a test, and a gate that passes from the first commit. A
  test creates a project from the template and runs the gate there, as in RM-35.
- **Libraries by topic:** each guide lists topics (for example command line, HTTP,
  validation, database, logging, dates, tests) with the recommended library and the
  allowed alternatives.
- **Languages:** guides exist for Python, TypeScript and JavaScript, Go, Rust, Zig, and
  C. New guides for C++, HTML and CSS, and assembly, the last one as a part of the C and
  C++ guides if it is too small for its own.
- **Order:** Python first, then TypeScript, Rust, and Go, then C, C++, and Zig.
- **Projects decide:** every recommendation can be changed in the configuration of the
  project. For tools this holds today (`LNG-008`). For libraries there is no such
  place: an allowed library needs a reason (`LNG-004`), and one to avoid needs an
  exception with an expiry date (`PRF-005`). A setting in `standards.toml` with the policy
  `free` (`PRF-040`) closes this gap, for example the preferred library for a topic. It
  changes the settings schema and therefore needs a specification.

### Contents of the Python template

Added on 2026-12-28 after a review of
[How to Set Up a Python Project for Agentic Coding](https://realpython.com/python-project-for-agentic-coding/):

- Code in `src/<package>/` and tests in `tests/`, as `uv init --package` starts it.
- Development tools in the uv group `[dependency-groups] dev`, pinned by `uv.lock`.
- The Ruff and mypy settings of the Python guide, with the banned libraries
  (`LNG-PY-021`).
- `.env` in `.gitignore`, and a committed `.env.example` that names each variable with a
  placeholder. It holds no real value (`SDC-001`).
- `AGENTS.md` as the only source of instructions, `CLAUDE.md` as a pointer (`ABL-043`).

Two things from the article are left out: a fixed coverage limit of 90%, because coverage
is a signal and no target (`VER-035`), and the `pre-commit` framework with its own copies
of the tools, because a second list of versions can differ from `uv.lock` (`LNG-011`).

## Decision

The owner asked on 2026-12-27 to put the idea on the roadmap. Scope and release are open.

## Open questions

- Where do the templates live? Proposed: in their own repositories, as in RM-35, because
  every project receives a copy of the standards and needs at most a few templates.
- Do existing projects receive later changes of a template? Plain copies do not;
  [Copier](https://copier.readthedocs.io/en/latest/comparisons/) can update them, but is
  one more tool.
- `LNG-014` adds a guide only when a repository first uses the language. Is it relaxed for
  C++, HTML and CSS, and assembly, or do these wait for the first project?
- Which rules, such as security, stay binding when a project chooses its own libraries?
