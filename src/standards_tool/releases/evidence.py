# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The checks of a release before its tag is set. Each returns a list of
findings, or None when the check does not apply."""
import datetime, json, re

from ..formats import load_toml
from ..foundation import SETTINGS, git, shown
from .history import files_between, file_at, merged_releases
from .tags import RELEASE_TAG, release_key

CHANGELOG = "CHANGELOG.md"
# Files that may hold the version, and where; the lock files repeat it.
VERSION_KEYS = {"pyproject.toml": ("project", "version"),
                "Cargo.toml": ("package", "version"),
                "package.json": ("version",)}
LOCK_FILES = {"package-lock.json", "npm-shrinkwrap.json", "Cargo.lock", "uv.lock",
              "poetry.lock"}
VERSION_HEADING = re.compile(r"##\s+\[?v?([0-9]+\.[0-9]+\.[0-9]+[^\]\s]*)\]?(.*)")
HEADING_DATE = re.compile(r"\s+-\s+([0-9]{4}-[0-9]{2}-[0-9]{2})\s*")
LTS_LINE = re.compile(r"(?:origin/)?lts/v([0-9]+)(?:\.([0-9]+))?")
MODES = ("owner", "second-person", "pre-approved")
LISTED = 5   # changed files named in a finding


def listed(files):
    more = f" and {len(files) - LISTED} more" if len(files) > LISTED else ""
    return ", ".join(shown(f) for f in files[:LISTED]) + more


def check_squash(commit, parents):
    if len(parents) > 1:
        return [f"{commit[:12]} is a merge commit; fix: squash-merge the release branch "
                "(GIT-069)"]
    return []


def check_line(version, line):
    """A release on lts/vN or lts/vN.M belongs to that version line."""
    m = LTS_LINE.fullmatch(line)
    if not m:
        return None
    major, minor = RELEASE_TAG.fullmatch(version).group(1, 2)
    if major != m.group(1) or m.group(2) not in (None, minor):
        return [f"{version} does not belong on {line}; fix: release it on the line of "
                "its version (GIT-046)"]
    return []


def check_tree(repo, commit, approved):
    changed = files_between(repo, approved, commit)
    if changed is None:
        return [f"cannot compare {commit[:12]} with {approved[:12]}; fix: fetch the "
                "full history"]
    if changed:
        return [f"the release commit {commit[:12]} differs from the approved commit "
                f"{approved[:12]} in {listed(changed)}; fix: prepare a new release branch "
                "from the current line and have it approved (VER-038)"]
    return []


def check_order(repo, version, commit):
    out = git(repo, "tag", "--merged", commit, "--list", "v[0-9]*") or ""
    tags = [t for t in out.splitlines() if RELEASE_TAG.fullmatch(t)]
    if not tags:
        return None
    last = max(tags, key=release_key)
    if release_key(version) <= release_key(last):
        return [f"{version} is not higher than {last}, which the release contains; fix: "
                "release a higher version (GIT-041, GIT-042)"]
    return []


def changelog_versions(text):
    """[(version, rest of the heading, body)] of the version sections."""
    sections = []
    for line in text.splitlines():
        if line.startswith("## "):
            m = VERSION_HEADING.fullmatch(line.rstrip())
            sections.append([m.group(1), m.group(2), ""] if m else [None, "", ""])
        elif sections and not line.startswith("#"):
            sections[-1][2] += line.strip()
    return [tuple(s) for s in sections if s[0]]


def is_date(text):
    try:
        return bool(datetime.date.fromisoformat(text))
    except ValueError:
        return False


def check_changelog(repo, version, commit):
    text = file_at(repo, commit, CHANGELOG)
    fix = f"fix: release with a dated entry for {version} (GIT-035, RDO-012)"
    if text is None:
        return [f"{CHANGELOG} is missing at {commit[:12]}; {fix}"]
    sections = changelog_versions(text)
    entry = next((s for s in sections if s[0] == version[1:]), None)
    if entry is None:
        return [f"{CHANGELOG} has no section for {version}; {fix}"]
    problems = []
    older = sections[sections.index(entry) + 1:][:1]
    if older and RELEASE_TAG.fullmatch(f"v{older[0][0]}") and \
            release_key(f"v{older[0][0]}") >= release_key(version):
        problems.append(f"{CHANGELOG}: {shown(older[0][0])} stands below {version}; fix: release "
                        "a higher version (GIT-041)")
    if entry is not sections[0]:
        problems.append(f"{CHANGELOG}: {shown(sections[0][0])} stands above {version}; fix: put "
                        "the newest version first (RDO-012)")
    date = HEADING_DATE.fullmatch(entry[1])
    if not date or not is_date(date.group(1)):
        problems.append(f"{CHANGELOG}: the heading of {version} has no valid date "
                        f"YYYY-MM-DD; {fix}")
    if not entry[2]:
        problems.append(f"{CHANGELOG}: the section of {version} is empty; {fix}")
    return problems


def same_version(name, value, version):
    """Whether a version of a metadata file means the release. Python writes
    v1.0.0-rc.1 as 1.0.0rc1 (PEP 440)."""
    plain = version[1:]
    if name == "pyproject.toml":
        short = re.sub(r"-(alpha|beta|rc)\.", lambda m: {"alpha": "a", "beta": "b"}.get(
            m.group(1), m.group(1)), plain)
        return value in (plain, short)
    return value == plain


def check_metadata(repo, version, commit):
    """The version in pyproject.toml, Cargo.toml, and package.json at the root,
    where the file states one. A private npm package needs none."""
    problems, compared = [], 0
    for name, keys in VERSION_KEYS.items():
        text = file_at(repo, commit, name)
        if text is None:
            continue
        try:
            data = json.loads(text) if name.endswith(".json") else load_toml(text)
        except (ValueError, RecursionError):
            problems.append(f"{name} cannot be read; fix: correct its syntax")
            continue
        value = data if isinstance(data, dict) else {}
        if value.get("private") is True:
            continue
        for key in keys:
            value = value.get(key) if isinstance(value, dict) else None
        if not isinstance(value, str):
            continue
        compared += 1
        if not same_version(name, value, version):
            problems.append(f"{name} states version {shown(value)}, not {version[1:]}; fix: "
                            "release with matching version metadata (GIT-035)")
    return problems if problems or compared else None


def foreign_files(files, metadata):
    """The files that are neither the changelog nor version metadata."""
    known = {CHANGELOG, *VERSION_KEYS, *LOCK_FILES, *metadata}
    return [f for f in files if f not in known]


def check_content(repo, commit, parents, metadata):
    """The release commit holds only the changelog and version metadata."""
    if not parents:
        return None
    changed = files_between(repo, parents[0], commit)
    if changed is None:
        return [f"cannot read the parent of {commit[:12]}; fix: fetch the full history"]
    foreign = foreign_files(changed, metadata)
    if foreign:
        return [f"the release commit changes {listed(foreign)}; fix: move the change to a "
                "branch of its own, or name a file that holds the version with --metadata "
                "(GIT-035)"]
    return []


def check_candidate(repo, version, commit, metadata):
    """A final release equals its last release candidate."""
    if "-" in version:
        return None
    tags = (git(repo, "tag", "--list", f"{version}-rc.*") or "").splitlines()
    merged = [v for v, _, _ in merged_releases(repo, commit)
              if v.startswith(f"{version}-rc.")]
    candidates = [v for v in {*tags, *merged} if RELEASE_TAG.fullmatch(v)]
    if not candidates:
        return None
    last = max(candidates, key=release_key)
    if last not in tags:
        return [f"the candidate {last} was merged but has no tag here; fix: run git fetch "
                "origin --tags, or tag the candidate first (GIT-036)"]
    changed = files_between(repo, f"refs/tags/{last}^{{commit}}", commit)
    if changed is None:
        return [f"cannot compare with {last}; fix: fetch the full history and all tags"]
    foreign = foreign_files(changed, metadata)
    if foreign:
        return [f"{version} differs from {last} in {listed(foreign)}; fix: release and test "
                "a new candidate, or name a file that holds the version with --metadata "
                "(GIT-044)"]
    return []


def approval_mode(repo, commit):
    """(mode, approvers, findings) of standards.toml at the commit."""
    text = file_at(repo, commit, SETTINGS)
    try:
        table = load_toml(text or "").get("approval", {})
    except ValueError:
        return "owner", [], [f"{SETTINGS} at {commit[:12]} is not valid TOML; fix: "
                             "correct the syntax"]
    table = table if isinstance(table, dict) else {}
    mode, approvers = table.get("mode", "owner"), table.get("approvers")
    if mode not in MODES:
        return "owner", [], [f"approval.mode of {SETTINGS} at {commit[:12]} is none of "
                             f"{', '.join(MODES)}; fix: correct the value (GIT-050)"]
    return mode, approvers if isinstance(approvers, list) else [], []


def check_approver(mode, approvers, findings, approver):
    if not findings and mode == "second-person" and approver not in approvers:
        return [f"{shown(approver)} is not in approval.approvers of {SETTINGS}; fix: get "
                "the approval of a listed person (GIT-052)"]
    return findings
