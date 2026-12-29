# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Whether the release has a proof of its checks."""
import datetime, json, re

from ..checks import judge_proof
from ..formats import load_toml, validate
from ..foundation import (
    NOT_UTF8, SETTINGS, SETTINGS_SCHEMA, commit_message, read, read_bytes,
)
from .history import file_at

PROOF_LIMIT = 1_000_000
OWN_KEYS = re.compile(r"(?:checks|repository\.exceptions)(?![^.\[])")   # what this check reads


def table_errors(bundle, data):
    """The errors of the settings schema in the keys that this check reads."""
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema, schema, [], errors)
    return [f"{SETTINGS}: {at}: {cause}; fix: {fix}" for at, cause, fix in errors
            if OWN_KEYS.match(at)]


def is_utf8(text):
    """Whether git read the text from UTF-8; it keeps other bytes as surrogates."""
    try:
        return text.encode("utf-8") is not None
    except UnicodeEncodeError:
        return False


def check_proof(repo, bundle, commit, line, tree, name):
    """(findings, proof lines for the tag). The findings are None when the release
    commit has no table [checks], or no readable settings."""
    settings = file_at(repo, commit, SETTINGS) or ""
    try:
        data = load_toml(settings)
    except ValueError:   # a finding of the approver
        return None, []
    if "checks" not in data:
        return None, []
    if not is_utf8(settings):
        return [f"{SETTINGS} at {commit[:12]} is {NOT_UTF8}"], []
    errors = table_errors(bundle, data)
    if errors:
        return errors, []
    occasion = ("release-lts" if line.removeprefix("origin/").startswith("lts/")
                else "release")
    text = commit_message(repo, commit) if name is None else read_bytes(name, PROOF_LIMIT)
    findings, lines = judge_proof(text, commit[:12] if name is None else name, occasion, tree,
                                  data, bundle, datetime.date.today())
    return [with_option(f) for f in findings], lines


def with_option(finding):
    """The merged message cannot be changed, so a missing proof comes as a file."""
    cause, _, _ = finding.partition("; fix: run the entry point and use")
    return finding if cause == finding else (
        f"{cause}; fix: run the entry point on this state and name its output with --proof")
