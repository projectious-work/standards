# RM-20 Checklist for EU duties of products

## 2026-12-24 Implementation

- **Scope:** a new on-demand standard `eu-obligations.md` with the prefix `EUO`,
  listed by the skill `s-security`.
- **Strength:** answering the checklist is SHOULD. `EUO-001` and `EUO-002` are
  MUST NOT, because a wrong claim of conformity or an unapproved report to an
  authority causes harm.
- **Sources:** Commission pages and guidance, the AI Act Service Desk, and for
  the articles and Annex I of the Cyber Resilience Act a private copy of the
  law ([springlex.eu](https://www.springlex.eu/en/packages/cra/cra-regulation/article-14/)),
  because EUR-Lex returned no text. Dates of the amended AI Act come from a
  [legal blog](https://www.nicfab.eu/en/posts/digital-omnibus-ai-official-journal/).
- **Open:** no lawyer has reviewed the text.

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-20, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.
