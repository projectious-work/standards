---
title: Make agent memory traceable and safe
status: adopted
recorded: 2026-12-24
source: review of public sources on agent tools, requested by the owner
roadmap: RM-41
---

## Problem or opportunity

`AUS-014` and `AUS-015` say what a memory note holds and that wrong notes are
corrected. They do not say how a reader recognises an old note, how two agents avoid
overwriting each other, or that text from outside must not become an instruction.

## Proposal

Source, date, author, and expiry (`AUS-029`); a check before writing (`AUS-030`); no
instructions from outside (`AUS-031`); traceable corrections (`AUS-032`). The Open
Knowledge Format of Google uses similar fields.

## Decision

The owner adopted the idea on 2026-12-24 for v5.0.0.

## Open questions

- Should the standards define a file format for notes?
