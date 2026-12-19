# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Checks of the text of a bundle.

Public API: the names imported below. Everything else is private.
"""
from .bundle_lint import lint_bundle
from .duplicates import lint_duplicates
from .history import lint_changelog, lint_vanished_ids, resolve_ref
from .placeholders import report_placeholders
from .rule_ids import BOLD_ID, RULE_ID, id_prefix, rule_prefixes
