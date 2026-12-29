# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Checks of the repository that uses the standards.

Public API: the names imported below. Everything else is private.
"""
from .checks import check_repository
from .config import cmd_config, settings_data
from .settings import check_settings
from .tunable import lint_setting_data, setting_notes, writing_language
