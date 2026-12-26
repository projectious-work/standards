# RM-35 Template for new MCP servers

## 2026-12-25 Implementation

- **Scope:** `ANI-073` and the repository `projectious-work/mcp-server-template`.
- **Own repository:** `STS-008` keeps MCP servers out of the standards. An own
  repository also gives new servers the template button of GitHub.
- **Python only:** a second language would double the upkeep. It follows when a server
  in that language is planned.
- **Working example instead of gaps to fill:** a server that searches notes. Its gate is
  green from the first commit, and a test renames a copy and runs the gate there.
- **What the SDK leaves open:** `mcp` 2.3.0 ignores unknown arguments, sets no time limit
  for a call, and answers invalid arguments without a next step. One small module of the
  template closes these gaps (`ANI-020`, `ANI-056`, `ANI-059`).
- **Not covered:** consequential tools and remote transport. They depend on the product.
- **Evaluation with a real model:** on 2026-12-26 the owner ran `evals/run.py` of the
  template with `claude-sonnet-5-6`; it passed 5 of 5 tasks.
