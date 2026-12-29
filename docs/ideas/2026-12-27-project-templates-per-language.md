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

### One command starts a project

```sh
python3 <standards clone>/scripts/standards.py new-project ../billing --language python --name billing
```

It copies the template into an empty directory, puts the name of the project in, writes
`standards.toml`, and installs the standards. It downloads nothing and starts no package
manager; it ends with the two commands that do, for Python `uv sync --locked` and
`sh scripts/check.sh`.

- **Place:** `templates/projects/<language>/` in this repository. A guide and its template
  then change in one pull request and carry one version. Projects do not receive the
  templates, because `install` copies only the bundle.
- **Not chosen: one repository per language**, the first proposal. It gives the template
  button of GitHub, but each change of a guide needs a second pull request elsewhere, and
  nothing notices when it is forgotten. The template for MCP servers stays where it is
  (`STS-008`).
- **Not chosen: Copier.** It can update existing projects, but every project then depends
  on one more tool. Instead, the changelog names each change of a template that an existing
  project should copy.

### What each template holds

| Part | Content |
|---|---|
| Example | A small program that works: rules without file access, one port, one adapter that validates its input, and a command line that wires them (`ARC-006` to `ARC-009`) |
| Tests | One for the rules, one for the program from outside, with valid and invalid input |
| Tools | The settings of the guide, versions pinned by a lockfile, a waiting time of 7 days for new versions where the package manager supports it (`SSC-031`) |
| Gate | One script that runs the verification commands of the guide. RM-70 replaces it by `scripts/check <occasion>` |
| Texts | `README.md`, `AGENTS.md`, `CLAUDE.md` as a pointer, `standards.toml`, `.gitignore`, `.env.example` |

A script creates a project from each template under another name and runs its gate. It
needs the network and the toolchains, so it is not a part of the unit tests: it runs when
a template or its guide changes, and before every release with updated versions.

### Libraries by topic

The table of each guide gets one row per topic, with the default and the allowed
alternatives. The list to avoid stays. Entries that the guides do not have today are in
*italics*. Each new package exists in its registry and
had a release in 2026; the choice itself is a judgement.

| Topic | Python | TypeScript | Go | Rust |
|---|---|---|---|---|
| Command line | *argparse*; Typer, Click | *`parseArgs` of Node.js*; commander | *`flag`*; cobra | clap |
| Configuration | *pydantic-settings* | *Zod over `process.env`* | *`os.Getenv`*; *caarlos0/env* | *serde with toml*; *config* |
| Validation | Pydantic | Zod; *Valibot* | *own constructors* | serde with *own constructors*; *garde* |
| HTTP client | *HTTPX2*; HTTPX | `fetch` | `net/http` | reqwest; *ureq* |
| Web service | *FastAPI*; *Litestar* | *Fastify*; *Hono* | `net/http` | *axum* |
| Database | SQLAlchemy; psycopg | Kysely with `pg`; postgres.js | pgx; `database/sql`, *sqlc* | sqlx; *rusqlite* |
| Migrations | *Alembic* | *Kysely* | *goose* | *sqlx* |
| Logging | `logging`; structlog | pino | `log/slog` | tracing |
| Dates | *`datetime` with `zoneinfo`*; *whenever* | date-fns; *temporal-polyfill* | *`time`* | *jiff*; *chrono* |
| Tables of data | *Polars*; *pandas*, *DuckDB* | – | – | – |
| Tests | pytest | Vitest; Playwright | `testing`, go-cmp | `cargo test`; *insta* |
| Property tests | Hypothesis | *fast-check* | *rapid* | proptest |

The first name is the default. psycopg (LGPL-3.0) and Hypothesis (MPL-2.0) need the
licence review of `SSC-009`.

### A project chooses its own libraries

```toml
[libraries.python]
http = "aiohttp"        # instead of the default of the guide
dates = "whenever"
```

- Whoever writes code reads this table first and takes the guide for all other topics. No
  reason and no approval is needed.
- `check` reports an unknown language or topic. It does not search the code for imports;
  the linter does that for banned libraries (`LNG-PY-021`).
- **These rules stay binding:** the check of name and publisher (`SSC-032`), the waiting
  time (`SSC-031`), licences (`SSC-007`), and the rules for cryptography and secrets. A
  library from the list to avoid still needs an exception with an expiry date (`PRF-005`).
- Formatters, linters, and other tools need no entry: the committed configuration of the
  project already wins (`LNG-008`).

### Languages

All of them come with the next release, as the owner decided on 2026-12-28:

- **Python, TypeScript, Go, and Rust:** template and topic table.
- **C and Zig:** a template. Their guides keep the short library list, because they start
  from the standard library.
- **C++:** a new guide with the key `cpp` and its template.
- **HTML and CSS:** a new guide with the key `web` and a template of a static page.
- **Assembly:** a section of the C and C++ guides, because it has no project layout and
  hardly any libraries of its own.

`LNG-014` therefore also allows a guide that the owner asks for before a repository uses
the language.

### What a trial showed on 2026-12-28

- **Python works.** A template of 16 files, about 280 lines besides the lockfile, passes
  its gate in under a second once installed, also after renaming and after installing the
  standards. A planted `import pickle`, a time without a zone, and a missing type were
  reported.
- **The TypeScript guide does not work with current versions.** TypeScript 7.1.2 is the
  current release, but typescript-eslint 8.76.0 stops with "does not support TS 7.0". The
  [arrangement that Microsoft describes](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)
  works: `tsc` from version 7, and version 6 under the name `typescript` for the linter. The guide
  has to name it. `eslint-plugin-import`, which `LNG-TS-018` relies on, does not declare support for
  ESLint 10 either; `eslint-plugin-import-x` does.
- **The same example works in TypeScript, Go, and Rust.** Each passed the verification
  commands of its guide: TypeScript with the arrangement above, Go 1.27.5 with golangci-lint
  2.16.0, and Rust 1.100.1. Their remaining files, renaming, and the installation of the
  standards were not tried yet.
- **HTTPX has a successor.** Pydantic continues it as
  [HTTPX2](https://github.com/pydantic/httpx2), and the MCP SDK 2.4.1 already depends on it.
  HTTPX still had a release on 2026-11-26, so it stays allowed.

The points on TypeScript and HTTPX show why a template has to be tested before each release: a
guide alone does not notice that its tools no longer fit together.

### What changes in the standards

- `language-guides.md`: `LNG-002`, `LNG-004`, `LNG-009`, and `LNG-014`, and new rules for the
  templates and `[libraries]`; the library tables of four guides; the TypeScript toolchain.
- The settings schema gains `[libraries]`, and `standards.py` gains `new-project`.
- A new specification `standards-project-templates@v1`, on top of the next versions of
  `standards` and `standards-architecture`.
- Nothing that a project must act on, so a minor release is enough for this part.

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

The owner asked on 2026-12-27 to put the idea on the roadmap, and on 2026-12-28 for this
draft. On the same day the owner accepted it, with the templates in this repository and
with all languages in the next release.

## Open questions

- Does a project often need another kind of start, such as a web service or a library?
  Proposed: one template per language first, and more only after a project missed it.
