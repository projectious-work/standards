---
title: Aleph Alpha in the list of compared model providers
status: adopted
recorded: 2026-12-25
source: owner, project chat of 2026-12-25
roadmap: RM-56
---

## Problem or opportunity

The base list of the model comparison has no provider from Germany. The owner
reviewed it for v5.0.0 (`MRT-018`), kept it, and suggested Aleph Alpha as an addition.

## Proposal

Add `Aleph Alpha` to the base list in `standards/model-routing.toml`. The list is also
part of `standards-model-routing@v2`, so the change needs a new version of that
specification.

## Decision

The owner suggested it on 2026-12-25 for a version after v5.0.0.

## Open questions

- Few values can be compared. The model card of
  [Kolibri 1](https://huggingface.co/Aleph-Alpha/Kolibri-1), read on 2026-12-25, gives
  27.7 in Terminal-Bench 2.1, while `models.toml` of this repository uses version 4.1.
  It has no score for the other benchmarks in that file, and no price for tokens. Without
  such values the charts leave the model out.
- Aleph Alpha and Cohere announced a merger in 2026. The name of the provider may change.
