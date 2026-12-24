---
title: Licence rules that fit what a repository passes on
status: adopted
recorded: 2026-12-24
source: product repositories, issues 74 and 75
roadmap: RM-14
---

## Problem or opportunity

- `SSC-007` covers "every dependency" without defining it. A repository that
  only offers install scripts or templates had its release blocked by the
  licences of programs that users download from their producers (issue 74).
- `Unicode-3.0` is in no row of the licence table, so `SSC-011` forbids it.
  Most Rust macros depend on `unicode-ident`, which carries it (issue 75).

## Proposal

- State the scope of the licence rules: what the repository distributes and
  what its software depends on, not separate programs that the user obtains
  directly from their producer (`SSC-030`).
- List `Unicode-3.0` as permissive (`SSC-008`).

## Open questions

- Should dependencies that are used only for development, build, or test stay
  in scope? The proposed text keeps them in.
