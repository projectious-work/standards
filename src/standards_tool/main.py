# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Install, regenerate, check, and scaffold a bundle of standards.

A bundle is the `standards/` directory of a standards repository. Its manifest
`standards/bundle.toml` names the bundle, its always-on standards, its skill
groups, its procedure skills, its limits, and the pinned anchor catalog; this
script holds none of those values. A consumer repository vendors the bundle as
`.standards/` (including this script and, when present, `git-graph.py`) and
gets two generated views:

- one skill per standard group, plus procedure skills, in
  `.agents/skills/s-*/SKILL.md`, with `.claude/skills/s-*` symlinks to them
  (skills from older versions named `standard-*` are removed on sync);
- an always-on block in the repository's `AGENTS.md` between the manifest's
  marker lines.

Usage (from a checkout of the standards repository at a release tag):

    python3 scripts/standards.py install <consumer-repo> [--allow-unreleased]
    python3 scripts/standards.py sync           # regenerate this repo's views
    python3 scripts/standards.py sync --check [--release] [--base <ref>]
                                                # lint bundle and settings,
                                                # report stale views; --release
                                                # fails on open placeholders;
                                                # --base adds checks against a ref
    python3 scripts/standards.py check-specs [--base <ref>]
    python3 scripts/standards.py new-project <dir> --language <key> [--name <name>]
        [--module <path>] [--allow-unreleased]  # start a project from a template

Usage inside a consumer repository:

    python3 .standards/standards.py check   # local edits, drift, bundle lint,
                                            # and standards.toml settings
    python3 .standards/standards.py sync    # regenerate skills and AGENTS.md
    python3 .standards/standards.py check-specs [--base <ref>]
    python3 .standards/standards.py config [<key>] [--explain] [--json]
                                            # settings in force
    python3 .standards/standards.py impact <rule ID> [--json]
                                            # what cites a rule
    python3 .standards/standards.py change-review --base <ref> [--check <record>]
                                            # files of a change and their review
    python3 .standards/standards.py adherence [--since <ref>]
                                            # skills used or missed, broken rules
    python3 .standards/standards.py model-charts [--check]
                                            # draw docs/models/ from models.toml
    python3 .standards/standards.py spec-page <slug>@v<N>... [--findings <file>]
            [--translation <slug>@v<N>:<language>=<file>]... [--hosted] > review.html
                                            # HTML page for an approval
    python3 .standards/standards.py check-plan [<occasion>
        [--base <ref>] [--proof <file> | --commit <ref>]]  # checks due, or check a proof
    python3 .standards/standards.py release-tag <version> --approved <commit>
        --approver <name> --channel <text> [--metadata <file>]... [--proof <file>]
        [--sign] [--check]
                                            # check a merged release and tag it

Every command accepts -h/--help; --version prints the bundle version; `--`
ends option parsing. Exit codes: 0 success, 1 check failures or operational
errors, 2 usage errors. Requires Python 3.11 or later (tomllib) and git.

The tool opens no network connection and starts no program but git; it never
runs repository content. Mode: consumer mode when `lock.json` lies beside this
script, else source mode.

`sync`, `sync --check`, and `check` lint the bundle: the manifest, rule IDs
(definition, prefix, uniqueness, references, retired IDs), agent briefings,
skill descriptions and always-on size, listed standards, purpose and anchor
lines, and relative links between standards. Placeholders of the form
`{{decide: <question>}}`, in a standard or in a string of `bundle.toml`, are
reported as open items. `check` and
`sync --check` validate the repository's `standards.toml` against
`schemas/repository-settings-v1.schema.json` and run the repository checks:
no `.github/workflows/`, `roadmap.yaml` against
`schemas/roadmap-v1.schema.json` (PyYAML when installed, else a stdlib YAML
subset), harness pointer files that link AGENTS.md, the product design file
(`DESIGN.md`: sections and brand version) for the `ui` profile or a
`[design]` table, the module map `modules.toml` when
`architecture.modularization` is `advanced`, the flag registry `flags.toml`
when it exists, the choice of models `models.toml` when it exists, the table
`[checks]` with its core, and
warnings for overdue feature flags, an old choice of models, a missing `[agents]`
table, color literals in the design file, and TODO/FIXME markers without a
ticket.
`check-specs` validates `docs/specs/<slug>/v<N>/` as the specification layout
standard defines, in each version that is new against `--base` or a draft also its
answers, summary, required sections, proofs, views, and drawings; ADR names and SPEC.toml decision references, development
note names and dated headings, and that `.agents/handover.md` never reaches
main.

`config`, here and in a consumer repository, prints the value in force of each
setting of `settings.toml`: from `standards.toml`, else the default of a declared
profile, else the company default. `--explain` adds the origin, the rule, and the
policy. A value that is weaker than its policy allows does not apply; `config`
warns, and `check` fails.

`spec-page`, here and in a consumer repository, prints one HTML page of the named
versions for the person who approves them. The answers in SPEC.toml and the rulebook
`review-parts.toml` of the bundle decide its parts: first what changes, how it looks,
what is open, the risks, and what to decide, then details, then the full contract. The
look comes from the theme that `theme.file` in `standards.toml` names, else from
`theme.toml` of the bundle. The page loads nothing and contains no script. The command writes no file; an error goes to stdout too, with
exit code 1.

`impact`, here and in a consumer repository, lists what depends on a rule: the
skills that carry its standard, the rules that cite it, and each other place in
the standards, the specifications, and the files of the repository. It writes
nothing.

`model-charts`, here and in a consumer repository, draws the Pareto charts and
the matrix of `models.toml` to `docs/models/`; `--check` only compares.

`change-review`, here and in a consumer repository, prints the empty review record
of the commits between `<ref>` and HEAD: one entry for each changed file, and one for
each test or check that the change touches, for example a test that is now skipped. The
reviewer fills it in; `--check` fails until each file is reviewed, or skipped with a
reason, and each touched test or check is called harmless or approved. It writes nothing
and does not judge the change. Uncommitted work is not part of it.

`adherence`, here and in a consumer repository, counts what the messages of the last
5,000 merges say: skills that were used or missed, rules that were found broken, and
skipped checks. It also lists the exceptions of `standards.toml`. Agents write these
lines where `adherence.record` is true. `--since` leaves out what the ref contains. It
writes nothing, and its exit code does not depend on the counts.

`check-plan`, here and in a consumer repository, prints which checks a push, a merge,
or a release needs: from `checks.toml` of the bundle and the table `[checks]` of
`standards.toml`. With an occasion (push, merge, merge-lts, release, release-lts) it
prints only the checks that are due. With `--base`, the branch that the change goes to, a
check that this branch asks for stays due when the change switches it off. `--proof` compares a proof, the lines that the
entry point of the repository printed, with them and with the files of HEAD;
`--commit` does the same with the message of a commit. It runs no check, writes
nothing, and cannot see whether a check really ran.

`new-project` copies the template `templates/projects/<language>/` into a new or empty
folder, puts in the name of the project, and installs the standards there. It starts no
package manager; the output names the next steps. If it fails, it removes what it
created. `--module` is the module path of a Go project.

`release-tag`, here and in a consumer repository, finds the merged commit
`chore(release): <version>` on `main` or an `lts/*` line, checks it, and sets the
annotated tag in this clone. `--approved` is the commit the person approved, that
is, the head of the release branch; its tree must equal the release. `--approver`
and `--channel` say who approved and where; both stand in the tag, which becomes
public with the repository. `--metadata` names a further file that holds the
version. If `standards.toml` has the table `[checks]`, the message of the release commit,
or the file of `--proof`, must hold a complete proof of the checks, which then stands in
the tag. `--sign` signs the tag with the key of git, and `--check` sets no tag. The
command contacts no server: run `git fetch origin --tags` before, and push the tag
after.

Never edit `.standards/` or the generated views by hand: change the standard
upstream, release it, and install the new version.
"""
import sys
from pathlib import Path

from .commands import consumer_context, consumer_main, source_main
from .foundation import (
    EXAMPLES_CONSUMER, EXAMPLES_SOURCE, LOCK, git, set_consumer_mode, shown, usage_error,
    usage_text,
)


def main(argv):
    script_dir = Path(__file__).resolve().parent
    consumer = (script_dir / LOCK).is_file()
    set_consumer_mode(consumer)
    if not argv:
        usage_error("a command is required; run with --help for details")
    options = argv[:argv.index("--")] if "--" in argv else argv
    if "-h" in options or "--help" in options:
        print((EXAMPLES_CONSUMER if consumer else EXAMPLES_SOURCE)
              + "\n" + usage_text() + "\n\n" + __doc__.strip())
        sys.exit(0)
    if argv == ["--version"]:
        if consumer:
            print(consumer_context()[2]["version"])
        else:
            print(git(script_dir.parent, "describe", "--tags", "--always")
                  or "unreleased")
        return
    if argv[0] == "--":  # everything after `--` is an operand
        if len(argv) == 1:
            usage_error("a command is required; run with --help for details")
        cmd, rest = argv[1], ["--", *argv[2:]]
    else:
        cmd, rest = argv[0], argv[1:]
    if cmd != "install" and "--" in rest:
        i = rest.index("--")
        if rest[i + 1:]:
            usage_error(f"{cmd}: unexpected operands {' '.join(map(shown, rest[i + 1:]))}")
        rest = rest[:i]
    if consumer:
        return consumer_main(cmd, rest)
    return source_main(script_dir.parent, cmd, rest)
