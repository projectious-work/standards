# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Lints that sync and check share."""
import sys

from ..bundle import lint_manifest
from ..foundation import qualify, report
from ..lint import lint_bundle
from ..models import lint_model_data
from ..repository import check_settings, lint_setting_data


def lint_and_settings(repo, bundle, m, prefix, settings):
    """Bundle lint, plus standards.toml when settings is true; print all.
    Return (lint ok, settings ok)."""
    warnings = []
    problems, defined, retired = lint_bundle(bundle, warnings, m)
    problems += lint_model_data(bundle)
    problems += lint_setting_data(bundle, defined, {f for _, f in m.always_on}
                                  | {f for _, _, files in m.skills for f in files})
    lint_ok = report(qualify(problems, prefix), qualify(warnings, prefix))
    settings_ok = True
    if settings:
        settings_ok = report(check_settings(repo, bundle, defined, retired))
    return lint_ok, settings_ok


def gate_manifest(bundle, m, prefix):
    """Exit 1 with the manifest findings when the manifest names a missing
    file: no view can be generated from it (SAU-010)."""
    problems, warnings = lint_manifest(bundle, m)
    if problems:
        report(qualify(problems, prefix), qualify(warnings, prefix))
        sys.exit(1)
