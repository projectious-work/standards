# v4.2.0

> Minor release: the licence rules say what they cover, the licence Unicode-3.0 is allowed, and three recommendations limit agents that read untrusted content or check actions.


Minor release: the licence rules say what they cover, the licence Unicode-3.0
is allowed, and three recommendations limit agents that read untrusted content
or check actions. There is nothing to migrate.

## Added

- `SDC-024` and `SDC-025`: an agent that reads untrusted content cannot read its
  own credentials and reaches only named network destinations. Roadmap: RM-13.
- `ANI-072`: a model-based check may refuse or escalate an operation, but not
  approve it. Approval modes built into agent harnesses are exempt. Roadmap:
  RM-13.

  `SDC-024`, `SDC-025`, and `ANI-072` are recommendations (SHOULD); a product
  has nothing it must do.
- `SSC-030`: the licence rules cover what a repository distributes and what its
  software depends on, including development dependencies. They do not cover a
  separate program that the user obtains directly from its producer. Roadmap:
  RM-14.

## Changed

- `SSC-008` lists `Unicode-3.0` as a permissive licence. An exception to
  `SSC-011` that a repository recorded for it can be removed. Roadmap: RM-14.


[GitHub release v4.2.0](https://github.com/projectious-work/standards/releases/tag/v4.2.0)


---
Source: https://projectious-work.github.io/standards/changelog/v4-2-0/index.md
