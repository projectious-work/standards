# Review and merge a change

> Find out which checks are due, review every file, and keep a proof.


These commands print what a review has to cover. They run no check and judge no code.

## Which checks are due?

```sh
python3 .standards/standards.py check-plan merge --base origin/main
```

The output lists each check with `always` or `changed`, that is, only when the change touches its subject. The other
occasions are `push`, `release`, `merge-lts`, and `release-lts`. A table `[checks]` in `standards.toml` changes the
defaults of [the check matrix](../../rules/software-verification-and-release-engineering.md).

## Review every file

```sh
python3 .standards/standards.py change-review --base origin/main > ../review.toml
```

The record has one entry for each changed file, and one for each test or check that the change removes, skips, or
weakens. Fill it in, then let the tool look for gaps:

```sh
python3 .standards/standards.py change-review --base origin/main --check ../review.toml
```

## Approve a specification

A specification under `docs/specs/` can be shown as one page for the person who approves it:

```sh
python3 .standards/standards.py spec-page payments-api@v2 > review.html
```

## See the history

```sh
python3 .standards/git-graph.py --output git-graph.html
```


---
Source: https://projectious-work.github.io/standards/docs/guides/review-and-merge/index.md
