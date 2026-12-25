# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The look of a page: colors, typefaces, and logo from one file.

Public API: the names imported below. Everything else is private.
"""
from .file import THEME, check_theme, load_theme, neutral_theme
from .css import logo_html, style_hash, theme_css
