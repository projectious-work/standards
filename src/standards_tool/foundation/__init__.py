# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Shared helpers without knowledge of standards. Any module may use it.

Public API: the names imported below. Everything else is private.
"""
from .console import (
    EXAMPLES_CONSUMER, EXAMPLES_SOURCE, bundle_of, fail, finding_exit, plain, printed, qualify,
    report, set_consumer_mode, shown, usage_error, usage_text,
)
from .files import (
    NOT_UTF8, OUTSIDE, SYMLINK_CAUSE, SYMLINK_FIX, digest, inside, read,
    links_outside, read_bytes, read_inside, symlink_finding, unsafe_target, write,
)
from .git import commit_message, git, git_blobs, git_exact
from .markdown import (
    anchors, code_spans, fence_count, find_table, heading_of, level2_sections, line_of,
    rows_of, section_lines, section_ranges, split_code, strip_fences, table_at, tables,
)
from .names import (
    ADRS, DEV_NOTES, HANDOVER, INDEX_FILES, LEGACY_SKILL_PREFIXES, LOCK, MANIFEST,
    MANIFEST_SCHEMA, ROADMAP, SETTINGS, SETTINGS_SCHEMA, SKILL_PREFIX, SOURCE_PREFIX,
    SPEC_REF, SPEC_ROOT, TEMPLATES, VENDOR_DIR,
)
from .options import parse_options
from .signs import seen
