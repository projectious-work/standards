# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Which checks are due at an occasion, and whether a proof accounts for them.

Public API: the names imported below. Everything else is private.
"""
from .command import cmd_check_plan
from .matrix import check_table, lint_check_data
from .proof import judge_proof, skipped_checks
