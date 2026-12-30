# RM-76 Closer checks for all languages and for YAML and Markdown

## 2026-12-29 Rules and tools

- **Scope:** new rules in eleven guides, new guides for YAML and Markdown, all
  recommendations or starting values. No contract changes: the contracts leave the list of
  languages to the standards.
- **How it was tried:** the tools ran on published packages. A finding is a place that breaks
  the limit; nobody judged each one.

| Language | Tried on | Findings with the chosen value |
|---|---|---|
| TypeScript | zod, fastify, pino, commander, undici; 497 files | `complexity` 15: 208; with 10: 349, with 20: 153 |
| Go | cobra, goose, chi, the MCP SDK; about 2,000 functions | `cyclop` 10: 59; with 15: 46 |
| Rust | clap_builder, jiff, insta, rusqlite, ureq; about 7,500 functions | `excessive_nesting` 6: 30; with 5: 96, with 4: 258 |
| C | cJSON, seven files of jq; about 400 functions | cognitive complexity 25: 31; with 15: 60 |
| C++ | headers of spdlog and CLI11 | cognitive complexity 25: 10; with 15: 24 |
| Shell | 80 scripts of Ubuntu | the three optional checks: 80, 244, and 86 beyond the 1,343 of the default |

- **TypeScript starts at 15, not 10:** ESLint counts `&&`, `??`, and `?.`, which Ruff does not.
- **Planted violations** were found by the settings for TypeScript, Go, Rust, CSS, Shell, SQL,
  Terraform, Ansible, YAML, workflows, and Markdown.

### Left out, with the reason

| Candidate | Reason |
|---|---|
| Clippy `cognitive_complexity` | Its own documentation says that it does not measure this |
| `gochecknoglobals` | 165 reports in four packages, many of them flags and tables that nobody changes |
| Time zones in Go, Rust, C, and C++ | A `time.Time` of Go always has a zone and jiff separates the types; no reliable rule for C and C++ |
| `eslint-plugin-sonarjs` | 15 dependencies and LGPL, for a measure close to `complexity` |
| `stylelint-plugin-use-baseline` | One maintainer, and it reports properties that do no harm where they are missing |
| zlinter for Zig | Written for the personal projects of its author; a search finds `catch {}` |
| Trivy, KICS, Checkov for Terraform | Releases of Trivy and the GitHub Action of KICS were compromised in March 2026 ([Aqua Security](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know/)); Checkov brings 46 direct dependencies |
| Several optional checks of ShellCheck | `require-variable-braces` alone adds 4,287 reports |
| ryl for YAML | Young; yamllint is established and already in the Ansible guide |

### Further languages and formats

- **TOML and JSON:** no guide. The tools that read these files report mistakes, and a schema
  check is in the YAML guide. Taplo had no release since August 2024.
- **OpenAPI, Kubernetes, Protocol Buffers:** a guide when a repository first uses them
  (`LNG-014`). check-jsonschema covers formats with a schema until then.
- **Java, Kotlin, Swift, C#, PHP, Lua, PowerShell:** the same; no repository uses them.
- **Dockerfile:** hadolint already covers what a tool finds. It misses a base image without a
  digest and a missing `USER`, which `LNG-DKR-018` says.

## 2026-12-30 Released in v5.4.0

- **Roadmap item:** RM-76, released in v5.4.0 (release commit c382fb8).
- **Checks on the release content:** 917 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.2.0, v5.0.0, v5.1.0,
  v5.2.0, and v5.3.0. The published tag was cloned, installed in an empty repository, and checked.
