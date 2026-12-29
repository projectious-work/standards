# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""What a bundle of standards is: files, manifest, briefings, lock.

Public API: the names imported below. Everything else is private.
"""
from .briefings import briefing, briefing_section, sections, title
from .lock import lock_data, verify_lock
from .manifest import lint_manifest, load_manifest, parse_manifest, require_manifest
from .sources import DiskSrc, MemSrc, rel, require_inside, standard_files
