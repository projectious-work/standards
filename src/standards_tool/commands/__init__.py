# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command line: install, sync, check, and dispatch.

Public API: the names imported below. Everything else is private.
"""
from .consumer import consumer_context, consumer_main
from .source import source_main
