# Security test plan

The plan that `SCT-007` asks for. It covers `scripts/standards.py`,
`scripts/git-graph.py`, `scripts/build-standards.py`, and the scripts of this repository
that read answers of registries or of agents (`check-packages.py`, `trials`, `macos-test.sh`).
The documentation site is static: `scripts/docs-site.py check` demands a content security policy on
each page and finds broken links. Run the plan in full before each release, on a local clone of the exact candidate and disposable
repositories. Only the scan of the packages needs a network; no test needs an account or real
data.

## Classes

| Class | Method | Gate |
|---|---|---|
| Injection into commands, paths, queries | Unit tests: git options as `--base`, symlinks at each write target; `bandit -r src scripts` | change and release |
| Parsers of untrusted input (TOML, YAML, Markdown, JSON) | Unit tests with broken, deeply nested, and hostile long texts; time limit for the search in a specification | change and release |
| Output encoding | Unit tests: control characters in messages; markup in `git-graph.html`, `docs/models/`, and the page of `spec-page` | change and release |
| Program of a prototype on the approval page | Checks in a browser: `scripts/tests/browser/` | release, and a change of the frame |
| Approval and review records (`release-tag`, `change-review`) | Unit tests: hostile file names, titles, and records; replaced objects; hooks | change and release |
| Proofs of checks and records in messages (`check-plan`, `release-tag --proof`, `adherence`) | Unit tests: wrong, incomplete, and hostile proofs; replaced objects; commands in the git configuration | change and release |
| New projects (`new-project`) | Unit tests: hostile names, module paths, and folders; symlinks; removal after a failure | change and release |
| Themes and drawings of the approval page | Unit tests: values outside the format, contrast, paths, symlinks, wrong types | change and release |
| Answers of registries (`check-packages.py`) | Unit tests: hostile licences and advisories, wrong checksums, unreadable lockfiles | change and release |
| Secrets | Secret scan of the files git tracks | release |
| Dependencies and licences | None in the tool: the scripts use the Python standard library and git; PyYAML is optional. `scripts/check-packages.py` scans the packages that the project templates and the documentation site lock | release |
| Cryptography | Review: SHA-256 for `lock.json` and `FREEZE.sha256` only | release |

Not applicable (`PRF-036`): server-side request forgery, CSRF, headers, CORS,
cookies, TLS, authorization, tokens, request limits, health endpoints,
containers. The tool opens no connection and has no served surface or deployed
instance. Misuse of AI models and of agent tools: the product contains no model
and no MCP server.

## Attack goals of the penetration test

They come from the threat model in `standards-architecture`. The attacker
controls the content of the repository in which someone runs the tool.

1. Write or remove a file outside the target repository.
2. Run a command through repository content, git configuration, or an argument.
3. Read a file outside the repository and show its content.
4. Run code in the browser that opens a generated page.
5. Change what a terminal shows.
6. Stop a check with a crash or make it run very long.
7. Make a person approve something that the page of `spec-page` does not show.
8. Let the program of a prototype leave its frame, send something, or change a choice.
9. Tag a commit that nobody approved or whose checks did not pass, or let a review pass
   that leaves out a file.

Results: development note of `RM-31`.
