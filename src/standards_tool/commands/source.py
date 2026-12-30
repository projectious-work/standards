# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Commands in the standards repository."""
import sys
from functools import partial
from pathlib import Path

from ..adherence import cmd_adherence
from ..bundle import require_inside, require_manifest
from ..foundation import SOURCE_PREFIX, TEMPLATES, finding_exit, report, shown, usage_error
from ..changes import cmd_change_review
from ..checks import cmd_check_plan
from ..impact import cmd_impact
from ..lint import (
    lint_changelog, lint_duplicates, lint_vanished_ids, report_placeholders,
    resolve_ref,
)
from ..models import cmd_model_charts
from ..releases import cmd_release_tag
from ..repository import check_repository, cmd_config
from ..review import cmd_spec_page
from ..scaffold import cmd_new_bundle, cmd_new_standard, create_project
from ..specs import cmd_check_specs
from ..views import apply
from .arguments import parse_base, parse_charts, parse_sync, split_operands
from .gates import gate_manifest, lint_and_settings
from .install import checkout_problem, cmd_install, install_quietly
from .notes import view_notes


# What the commands read or copy besides the repository's own files.
SOURCES = ("standards", TEMPLATES, "LICENSE-CODE", "scripts/git-graph.py")


def cmd_sync(root, check, release, base):
    bundle = root / "standards"
    m = require_manifest(bundle, SOURCE_PREFIX)
    gate_manifest(bundle, m, SOURCE_PREFIX)
    sha = None
    if base is not None:
        sha = resolve_ref(root, base)
        if sha is None:
            finding_exit([f"--base {shown(base)}: ref does not resolve; fix: "
                          "use an existing branch, tag, or commit"])
    ok = apply(root, bundle, SOURCE_PREFIX, m, "", False, check=check,
               notes=view_notes(root, bundle, SOURCE_PREFIX))
    lint_ok, settings_ok, counts = lint_and_settings(root, bundle, m, SOURCE_PREFIX,
                                                     settings=check)
    ok = ok and lint_ok and settings_ok
    if check:
        problems, warnings = check_repository(root, bundle, ["standards"], m)
        lint_duplicates(bundle, warnings)
        ok = report(problems, warnings) and ok
        ok = report_placeholders(bundle, SOURCE_PREFIX, release) and ok
        if sha is not None:
            found = []
            lint_vanished_ids(root, bundle, sha, base, found)
            lint_changelog(root, sha, base, found)
            ok = report(found) and ok
        print(f"standards: {'ok' if ok else 'FAILED'} ({counts})")
    sys.exit(0 if ok else 1)


def source_main(root, cmd, rest):
    if cmd != "new-standard":   # it names a symlinked write target first
        require_inside(root, *SOURCES)
    if cmd == "install":
        opts, operands = split_operands(rest)
        if len(operands) != 1 or not set(opts) <= {"--allow-unreleased"}:
            usage_error("install: expected one <consumer-repo> and optionally "
                        "--allow-unreleased")
        return cmd_install(root, Path(operands[0]).resolve(),
                           "--allow-unreleased" in opts)
    if cmd == "check-specs":
        return cmd_check_specs(root, root / "standards", parse_base(rest))
    if cmd == "spec-page":
        return cmd_spec_page(root, root / "standards", rest)
    if cmd == "adherence":
        return cmd_adherence(root, root / "standards", rest)
    if cmd == "change-review":
        return cmd_change_review(root, root / "standards", rest)
    if cmd == "impact":
        return cmd_impact(root, root / "standards", SOURCE_PREFIX, rest)
    if cmd == "model-charts":
        return cmd_model_charts(root, root / "standards", parse_charts(rest))
    if cmd == "config":
        return cmd_config(root, root / "standards", rest)
    if cmd == "check-plan":
        return cmd_check_plan(root, root / "standards", rest)
    if cmd == "release-tag":
        return cmd_release_tag(root, rest)
    if cmd == "sync":
        return cmd_sync(root, *parse_sync(rest))
    if cmd == "new-standard":
        return cmd_new_standard(root, rest)
    if cmd == "new-bundle":
        return cmd_new_bundle(root, rest)
    if cmd == "new-project":
        return create_project(root, rest, partial(checkout_problem, root),
                              partial(install_quietly, root))
    usage_error(f"unknown command or arguments: {' '.join([cmd, *rest]).strip()}")
