# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The check-specs command."""
import sys

from ..foundation import SPEC_ROOT, qualify, report
from .content import SECURITY_HEADING, check_basis, check_fields, has_security_section
from .freeze import (
    base_versions, check_against_base, check_changes, check_frozen_state,
    frozen_before_architecture,
)
from .landscape import check_landscape
from .readable import check_readable
from .records import (
    adr_numbers, check_decisions, check_dev_notes, check_handover, roadmap_ids,
)
from .rulebook import load_rulebook
from .versions import LEGACY_SPEC_ROOT, legacy_spec_dirs, load_version, scan_specs


def cmd_check_specs(root, bundle, base):
    errors, found = [], []
    book = load_rulebook(bundle, found)
    errors += qualify(found, f"{bundle.name}/")
    legacy = legacy_spec_dirs(root)
    if legacy:
        errors.append(f"{LEGACY_SPEC_ROOT}/: specifications {legacy} live outside "
                      f"{SPEC_ROOT}/; fix: on a chore/ branch run "
                      f"`mkdir -p docs && git mv {LEGACY_SPEC_ROOT} {SPEC_ROOT}`")
    at_base = base_versions(root, base) if base else {}
    versions, checked = {}, 0
    for slug, numbers in scan_specs(root, errors).items():
        for n in numbers:
            checked += 1
            where = f"{SPEC_ROOT}/{slug}/v{n}"
            vdir = root / where
            meta = load_version(vdir, where, errors)
            if meta is None:
                continue
            status = meta.get("status")
            frozen_before = not base or at_base.get((slug, n), {}).get("frozen")
            is_legacy = "kind" not in meta and status == "frozen" and frozen_before
            versions[(slug, n)] = {
                "slug": slug, "n": n, "dir": vdir, "where": where, "meta": meta,
                "status": status, "legacy": is_legacy,
                "kind": "feature" if is_legacy else meta.get("kind")}
    kinds_by_slug = {}
    for v in versions.values():
        kind = v["kind"]
        kinds_by_slug.setdefault(v["slug"], set()).add(
            kind if kind is None or isinstance(kind, str) else repr(kind))
    for slug, kinds in sorted(kinds_by_slug.items()):
        if len(kinds) > 1:
            errors.append(f"{SPEC_ROOT}/{slug}: kind differs between versions "
                          f"({', '.join(sorted(map(str, kinds)))}); fix: keep "
                          "one kind per slug")
    has_arch = any(v["kind"] == "architecture" for v in versions.values())
    adrs, warnings = adr_numbers(root, errors), []
    for key in sorted(versions):
        v = versions[key]
        check_fields(v, errors)
        if not v["legacy"]:
            check_decisions(v, adrs, errors)
            settled = (at_base.get(key, {}).get("frozen", False) if base
                       else v["status"] == "frozen"
                       and frozen_before_architecture(root, *key))
            check_basis(v, versions, has_arch, errors, settled)
            if not has_security_section(v["dir"] / "requirements.md"):
                errors.append(f"{v['where']}/requirements.md: no non-empty "
                              f"'{SECURITY_HEADING}' section; fix: add it "
                              "(SPL-029)")
            if book and (v["status"] == "draft" or base and
                         not at_base.get(key, {}).get("frozen")):
                check_readable(v, book, errors, warnings)
        require_tag = not base or at_base.get(key, {}).get("frozen", False)
        check_frozen_state(root, v, require_tag, errors, warnings)
        check_changes(v, errors)
    if base:
        check_against_base(root, base, at_base, errors)
    counts = f"{checked} versions checked"
    if not (root / SPEC_ROOT).exists():
        counts += f": no {SPEC_ROOT}/ directory"
    elif not checked:
        errors.append(f"{SPEC_ROOT}/: no version was checked; fix: add a version "
                      "or remove the empty directory")
    check_landscape(root, versions, errors, warnings)
    check_dev_notes(root, roadmap_ids(root), errors)
    check_handover(root, base, errors, warnings)
    report(errors, warnings)
    print(f"specifications: {'ok' if not errors else f'{len(errors)} error(s)'} ({counts})")
    sys.exit(1 if errors else 0)
