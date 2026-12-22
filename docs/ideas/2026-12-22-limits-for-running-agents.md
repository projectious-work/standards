---
title: Limits for running agents that read untrusted content or approve actions
status: adopted
recorded: 2026-12-22
source: portfolio coordination, issue 66 (proposals S3 and S4)
roadmap: RM-13
---

## Problem or opportunity

- `SDC-001` to `SDC-004` cover how credentials are stored and scoped, and
  `OPS-010` the network of deployed workloads. Neither covers an agent that
  reads untrusted content and can also read its own credentials.
- `ANI-036` and `ANI-038` rule out authority from a model's identity and
  self-approval, but not a model that is used as an automatic approver.

## Proposal

- **Credentials and network (S3):** an agent that reads untrusted content
  SHOULD use credentials that stay outside its environment, for example
  inserted by a gateway. Otherwise they are short-lived, limited to the task,
  and named as a risk. Outbound access SHOULD be limited to named destinations.
  Owner of the topic: the secrets standard, linked from agent building.
- **Model-based checks (S4):** a model-based check may refuse or escalate. It
  does not grant what the policy would not grant, and its failure never opens
  access. Owner of the topic: agent-native product interfaces, next to
  `ANI-038`.

## Decisions of the owner, 2026-12-22

- **S3:** adopted as SHOULD, also for agents on a developer's machine
  (`SDC-024`, `SDC-025`).
- **S4:** a model-based check may refuse or escalate, but never approve
  (`ANI-072`). Approval modes built into agent harnesses are exempt.

## Open questions

- Should the three rules become MUST in the next major release?
