---
title: Parts of the approval page that the reader operates
status: adopted
recorded: 2026-12-25
source: owner, project thread of 2026-12-25
roadmap: RM-55
---

## Problem or opportunity

The page for an approval shows screens and diagrams as pictures. Some decisions are
easier when the reader can try them: click through a screen flow, put work in an
order, or change a value and see the effect.

## Proposal

A second stage of the page adds a prototype to click, an order of work to sort,
switches, and a tuner for texts and values. The file `interfaces.toml` of
`standards-contract-review@v2` reserves the names `prototype`, `priority`, `flags`,
and `tuner`.

## Decision

The owner chose two stages on 2026-12-25: parts to read in v5.0.0, parts to operate
in v5.1.0.

## Open questions

- These parts need a script in the page. The current page has none, and its security
  rests on that. The specification has to say which script may run and how a test
  shows that text of a specification cannot become code.
- How the choices of the reader get back into the specification.
