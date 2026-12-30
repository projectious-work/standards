# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Commands in a consumer repository."""
import json, sys
from pathlib import Path

from ..bundle import (
    lint_manifest, load_manifest, require_inside, require_manifest, verify_lock,
)
from ..foundation import (
    LOCK, SETTINGS, VENDOR_DIR, fail, qualify, read, report, usage_error,
)
from ..adherence import cmd_adherence
from ..changes import cmd_change_review
from ..checks import cmd_check_plan
from ..impact import cmd_impact
from ..lint import report_placeholders
from ..models import cmd_model_charts
from ..releases import cmd_release_tag
from ..repository import check_repository, cmd_config
from ..review import cmd_spec_page
from ..specs import cmd_check_specs
from ..views import apply
from .arguments import parse_base, parse_charts
from .gates import gate_manifest, lint_and_settings
from .notes import view_notes


def consumer_context():
    bundle = Path(__file__).resolve().parent
    lock_path = bundle / LOCK
    if not lock_path.is_file():
        fail(f"{lock_path} not found; install the standards first")
    require_inside(bundle.parent, bundle.name)
    return bundle.parent, bundle, json.loads(read(lock_path))


def consumer_main(cmd, rest):
    target, bundle, lock = consumer_context()
    prefix = f"{VENDOR_DIR}/"
    if cmd == "check" and not rest:
        failed, counts = [], "0 standards, 0 rules, 0 skills checked"
        if not verify_lock(bundle, lock):
            failed.append("vendored files modified")
        m, findings = load_manifest(bundle)
        if m is None:
            report(qualify(findings, prefix))
            failed.append("manifest invalid")
            label = "standards"
        else:
            label = m.title
            missing, _ = lint_manifest(bundle, m)
            if missing:
                report(qualify(missing, prefix))
                failed.append("manifest invalid")
            elif not apply(target, bundle, prefix, m, lock["version"], True,
                           check=True, notes=view_notes(target, bundle, prefix)):
                failed.append("generated views stale")
            lint_ok, settings_ok, counts = lint_and_settings(
                target, bundle, m, prefix, settings=True)
            if not lint_ok:
                failed.append("bundle lint")
            if not settings_ok:
                failed.append(f"{SETTINGS} missing"
                              if not (target / SETTINGS).is_file()
                              else f"{SETTINGS} invalid")
            report_placeholders(bundle, prefix, release=False)
            if not report(*check_repository(target, bundle, [VENDOR_DIR], m)):
                failed.append("repository checks")
        status = (f"ok ({counts})" if not failed else
                  f"FAILED ({', '.join(failed)}; {counts})")
        print(f"{label} {lock['version']}: {status}")
        sys.exit(0 if not failed else 1)
    if cmd == "sync" and not rest:
        if not verify_lock(bundle, lock):
            fail(f"{VENDOR_DIR}/ was edited; reinstall a release instead")
        m = require_manifest(bundle, prefix)
        gate_manifest(bundle, m, prefix)
        apply(target, bundle, prefix, m, lock["version"], True, check=False,
              notes=view_notes(target, bundle, prefix))
        lint_ok, settings_ok, _ = lint_and_settings(target, bundle, m, prefix,
                                                    settings=False)
        sys.exit(0 if lint_ok and settings_ok else 1)
    if cmd == "config":
        return cmd_config(target, bundle, rest)
    if cmd == "spec-page":
        return cmd_spec_page(target, bundle, rest)
    if cmd == "adherence":
        return cmd_adherence(target, bundle, rest)
    if cmd == "change-review":
        return cmd_change_review(target, bundle, rest)
    if cmd == "impact":
        return cmd_impact(target, bundle, prefix, rest)
    if cmd == "model-charts":
        return cmd_model_charts(target, bundle, parse_charts(rest))
    if cmd == "check-plan":
        return cmd_check_plan(target, bundle, rest)
    if cmd == "release-tag":
        return cmd_release_tag(target, rest)
    if cmd == "check-specs":
        return cmd_check_specs(target, bundle, parse_base(rest))
    usage_error(f"unknown command or arguments: {' '.join([cmd, *rest]).strip()}")
