# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Lints that sync and check share."""
import sys

from ..adherence import lint_request
from ..bundle import lint_manifest, rel, standard_files
from ..changes import lint_safeguards
from ..checks import lint_check_data
from ..foundation import qualify, report
from ..lint import lint_bundle
from ..models import lint_model_data
from ..repository import check_settings, lint_setting_data
from ..specs import load_rulebook
from ..theme import THEME, neutral_theme


def lint_and_settings(repo, bundle, m, prefix, settings):
    """Bundle lint, plus standards.toml when settings is true; print all.
    Return (lint ok, settings ok, counts of what was checked). A check, that
    is, a run with settings, fails when it finds no standard or no rule."""
    warnings = []
    problems, defined, retired = lint_bundle(bundle, warnings, m)
    problems += lint_model_data(bundle)
    problems += lint_setting_data(bundle, defined, {f for _, f in m.always_on}
                                  | {f for _, _, files in m.skills for f in files})
    problems += lint_request(bundle)
    problems += lint_check_data(bundle, defined)
    problems += lint_safeguards(bundle)
    load_rulebook(bundle, problems)
    found = []
    neutral_theme(bundle, found)
    problems += [f"{THEME}: {p}; fix: correct the theme (UID-047)" for p in found]
    standards = [f for f in standard_files(bundle) if rel(bundle, f) != "README.md"]
    skills = m.skill_names()
    if settings:
        problems += [f": no {what} was checked; fix: restore the files of the bundle"
                     for what, found in (("standard", standards), ("rule", defined))
                     if not found]
    lint_ok = report(qualify(problems, prefix), qualify(warnings, prefix))
    settings_ok = True
    if settings:
        settings_ok = report(check_settings(repo, bundle, defined, retired))
    counts = (f"{len(standards)} standards, {len(defined)} rules, "
              f"{len(skills)} skills checked")
    return lint_ok, settings_ok, counts


def gate_manifest(bundle, m, prefix):
    """Exit 1 with the manifest findings when the manifest names a missing
    file: no view can be generated from it (SAU-010)."""
    problems, warnings = lint_manifest(bundle, m)
    if problems:
        report(qualify(problems, prefix), qualify(warnings, prefix))
        sys.exit(1)
