# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Usage texts, findings, and exit codes."""
import re, sys

from .names import SOURCE_PREFIX, VENDOR_DIR

USAGE_SOURCE = """\
usage (standards repository):
  standards.py install <consumer-repo> [--allow-unreleased]
  standards.py sync [--check [--release] [--base <ref>]]
  standards.py check-specs [--base <ref>]
  standards.py config [<key>] [--explain] [--json]
  standards.py impact <rule ID> [--json]
  standards.py change-review --base <ref> [--check <record>]
  standards.py adherence [--since <ref>]
  standards.py spec-page <slug>@v<N>... [--findings <file>]
                         [--translation <slug>@v<N>:<language>=<file>]... [--hosted]
  standards.py model-charts [--check]
  standards.py check-plan [<occasion> [--base <ref>] [--proof <file> | --commit <ref>]]
  standards.py release-tag <version> --approved <commit> --approver <name>
                           --channel <text> [--metadata <file>]... [--proof <file>]
                           [--sign] [--check]
  standards.py new-standard --file <name> --prefix <PFX> --kind <kind> --title <text>
                            [--skill <name> | --on-demand <skill>]
  standards.py new-bundle <dir> --name <slug> --owner <text>
  standards.py new-project <dir> --language <key> [--name <name>] [--module <path>]
                           [--allow-unreleased]
options: -h, --help   show this help; --version   print the bundle version"""

USAGE_CONSUMER = """\
usage (consumer repository, as .standards/standards.py):
  standards.py check | sync | check-specs [--base <ref>] |
               config [<key>] [--explain] [--json] |
               impact <rule ID> [--json] | model-charts [--check] |
               change-review --base <ref> [--check <record>] |
               adherence [--since <ref>] |
               spec-page <slug>@v<N>... [--findings <file>]
                         [--translation <slug>@v<N>:<language>=<file>]... [--hosted] |
               check-plan [<occasion> [--base <ref>] [--proof <file> | --commit <ref>]] |
               release-tag <version> --approved <commit> --approver <name>
                           --channel <text> [--metadata <file>]... [--proof <file>]
                           [--sign] [--check]
options: -h, --help   show this help; --version   print the bundle version"""

EXAMPLES_SOURCE = """\
examples:
  python3 scripts/standards.py install ../my-app        # from a release tag
  python3 scripts/standards.py sync --check             # in the standards repository
  python3 scripts/standards.py new-standard --file release-notes.md --prefix RLN \\
      --kind process --title "Release notes" --skill s-git-and-releases
"""

EXAMPLES_CONSUMER = """\
examples:
  python3 .standards/standards.py check                 # in a consumer repository
  python3 .standards/standards.py check-specs --base main
  python3 .standards/standards.py config agents.review_rounds
  python3 .standards/standards.py check-plan merge --base origin/main --proof ../proof.txt
  python3 .standards/standards.py spec-page payments-api@v2 --findings review.md > review.html
"""

CONSUMER_MODE = False   # set by main(): lock.json beside the script


def set_consumer_mode(consumer):
    global CONSUMER_MODE
    CONSUMER_MODE = consumer


def bundle_of(repo):
    """The bundle that this tool belongs to, in the repository it works on."""
    return repo / (VENDOR_DIR if CONSUMER_MODE else SOURCE_PREFIX)


def usage_text():
    return USAGE_CONSUMER if CONSUMER_MODE else USAGE_SOURCE


UNSAFE_CHARS = re.compile(r"\n(?=\S)|[\x00-\x09\x0b-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]")


def plain(msg):
    """A message without control characters. Names and values from files can
    hold them, and they would change what a terminal shows or start a line that
    looks like another finding. An indented line, as in an example, stays."""
    return UNSAFE_CHARS.sub(lambda m: shown(m.group()), str(msg))


def fail(msg):
    """Operational error: exit 1 with cause, location, and fix in msg."""
    sys.exit(f"error: {plain(msg)}")


def finding_exit(findings):
    """Print findings on stdout, one `error:` line each; exit 1."""
    for f in findings:
        print(f"error: {plain(f)}")
    sys.exit(1)


def usage_error(msg):
    """Usage error: print the usage, then the error last; exit 2."""
    print(f"{usage_text()}\nerror: {msg}", file=sys.stderr)
    sys.exit(2)


def qualify(problems, prefix):
    """Prefix bundle-relative findings with the bundle root (repository
    relative paths, STA-040); findings without a file are left as they are."""
    return [p if p.startswith(("always-on context", "--")) else prefix + p
            for p in problems]


def report(problems, warnings=()):
    for w in warnings:
        print(f"warning: {plain(w)}", file=sys.stderr)
    for p in problems:
        print(f"error: {plain(p)}")
    return not problems


def shown(value):
    """A value as printed in a finding: one line, ASCII."""
    return value.encode("unicode_escape").decode("ascii")


def printed(value):
    """A value on a line of its own in an output: unchanged where it is printable."""
    return value if value.isprintable() else shown(value)
