# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Release tags: their form and order, and the command release-tag.

Public API: the names imported below. Everything else is private.
"""
from .command import cmd_release_tag
from .tags import RELEASE_TAG, release_key, release_tag
