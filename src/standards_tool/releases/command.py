# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command release-tag."""
import os, re

from ..foundation import (
    bundle_of, fail, finding_exit, git, parse_options, shown, usage_error,
)
from ..lint import resolve_ref
from .evidence import (
    approval_mode, check_approver, check_candidate, check_changelog, check_content,
    check_line, check_metadata, check_order, check_squash, check_tree,
)
from .gates import check_proof
from .history import release_commits, release_lines
from .tags import RELEASE_TAG

STAGE = re.compile(r"(?:alpha|beta|rc)\.[1-9][0-9]*")
REQUIRED = ("--approved", "--approver", "--channel")
RECORD_MAX = 200
NO_HOOKS = ("-c", f"core.hooksPath={os.devnull}")   # a hook may be repository content


def parse_release_tag(rest):
    """(version, options) of the arguments."""
    opts, operands = parse_options("release-tag", rest, (*REQUIRED, "--proof"),
                                   flags=("--check", "--sign"), repeated=("--metadata",))
    if len(operands) != 1:
        usage_error("release-tag: expected one version, for example v1.4.0")
    m = RELEASE_TAG.fullmatch(operands[0])
    if not m or not (m.group(4) is None or STAGE.fullmatch(m.group(4))):
        usage_error(f"release-tag: {shown(operands[0])} is not a version of the form "
                    "vX.Y.Z or vX.Y.Z-<alpha|beta|rc>.N")
    for name in REQUIRED:
        value = opts.get(name)
        if value is None:
            usage_error(f"release-tag: {name} is missing")
        if not value.strip() or not value.isprintable() or len(value) > RECORD_MAX:
            usage_error(f"release-tag: {name} needs one line of 1 to {RECORD_MAX} "
                        "printable characters")
    return operands[0], opts


def tag_object(repo, version):
    return git(repo, "rev-parse", "-q", "--verify", f"refs/tags/{version}")


def find_release(repo, version):
    """(commit, line, parents) of the merged release; exit 1 without exactly one."""
    lines = release_lines(repo)
    if not lines:
        finding_exit([f"release-tag: no branch main or lts/* in {repo}; fix: run the "
                      "command in a clone of the repository"])
    found = release_commits(repo, version, lines)
    names = ", ".join(name for name, _ in lines)
    if not found:
        finding_exit([f"release-tag: no commit 'chore(release): {version}' on {names}; "
                      "fix: merge the release branch, then run git fetch origin --tags"])
    if len(found) > 1:
        places = ", ".join(f"{sha[:12]} on {line}" for sha, (line, _) in found.items())
        finding_exit([f"release-tag: {version} was released more than once: {places}; "
                      "fix: release one of them under another version (GIT-038)"])
    (commit, (line, parents)), = found.items()
    return commit, line, parents


def tag_message(version, line, approved, tree, mode, opts, proof):
    return (f"{version}\n\n"
            f"Release-line: {line.removeprefix('origin/')}\n"
            f"Approved-commit: {approved}\n"
            f"Approved-tree: {tree}\n"
            f"Approved-by: {opts['--approver']}\n"
            f"Approval-mode: {mode}\n"
            f"Approval-channel: {opts['--channel']}\n"
            + "".join(f"{line}\n" for line in proof))


def create_tag(repo, version, commit, message, sign):
    if git(repo, "var", "GIT_COMMITTER_IDENT") is None:
        fail("release-tag: git knows no name and email for the tag; fix: set user.name "
             "and user.email")
    if git(repo, *NO_HOOKS, "tag", "-s" if sign else "-a", "-F", "-", version, commit,
           stdin=message) is None:
        fail(f"release-tag: git did not create the tag {version}; fix: check the signing "
             "key and the write access to the repository, then rerun")
    if (git(repo, "cat-file", "-t", f"refs/tags/{version}") != "tag"
            or resolve_ref(repo, f"refs/tags/{version}") != commit):
        fail(f"release-tag: the tag {version} does not point to {commit}; fix: do not "
             "push it, delete the local tag, and rerun")


def cmd_release_tag(repo, rest):
    """Check a merged release and set its annotated tag."""
    version, opts = parse_release_tag(rest)
    if git(repo, "rev-parse", "--git-dir") is None:
        fail(f"release-tag: {repo} is not a git repository; fix: run the command in one")
    if tag_object(repo, version):
        finding_exit([f"release-tag: the tag {version} exists; fix: never move a tag, "
                      "release a new version (GIT-039)"])
    commit, line, parents = find_release(repo, version)
    approved = resolve_ref(repo, opts["--approved"])
    if approved is None:
        finding_exit([f"release-tag: --approved {shown(opts['--approved'])} names no "
                      "commit here; fix: fetch the head of the release branch or of its "
                      "pull request"])
    if approved == commit:
        finding_exit([f"release-tag: --approved names the release commit {commit[:12]} "
                      "itself; fix: name the approved head of the release branch, for "
                      "example refs/pull/<number>/head after fetching it"])
    metadata = opts.get("--metadata", [])
    mode, approvers, findings = approval_mode(repo, commit)
    tree = git(repo, "rev-parse", f"{commit}^{{tree}}")
    unproven, proof = check_proof(repo, bundle_of(repo), commit, line, tree, opts.get("--proof"))
    results = {
        "squash commit": check_squash(commit, parents),
        "version line": check_line(version, line),
        "approved tree": check_tree(repo, commit, approved),
        "version order": check_order(repo, version, commit),
        "changelog": check_changelog(repo, version, commit),
        "version metadata": check_metadata(repo, version, commit),
        "release content": check_content(repo, commit, parents, metadata),
        "release candidate": check_candidate(repo, version, commit, metadata),
        "approver": check_approver(mode, approvers, findings, opts["--approver"]),
        "checks": unproven,
    }
    print(f"release: {version}, commit {commit} on {line}")
    for name, problems in results.items():
        state = "does not apply" if problems is None else "FAILED" if problems else "ok"
        print(f"  {name}: {state}")
    problems = [p for found in results.values() for p in found or []]
    if problems:
        finding_exit([f"release-tag: {p}" for p in problems])
    if "--check" in opts:
        print(f"{version}: ready, no tag set (--check)")
        return
    create_tag(repo, version, commit,
               tag_message(version, line, approved, tree, mode, opts, proof),
               "--sign" in opts)
    print(f"{version}: tag set in this clone\nnext: git push origin refs/tags/{version}")
