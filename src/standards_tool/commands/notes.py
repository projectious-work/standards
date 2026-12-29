# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""What the settings of a repository add to its generated views."""
from ..adherence import request_text
from ..repository import setting_notes
from ..views import BLOCK_END


def view_notes(repo, bundle, prefix):
    """{place: text}: a standard, or the end of the AGENTS.md block."""
    request = request_text(repo, bundle, prefix)
    return {**setting_notes(repo, bundle), **({BLOCK_END: request} if request else {})}
