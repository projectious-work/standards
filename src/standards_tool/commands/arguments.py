# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Arguments of sync, check-specs, model-charts, and install."""

from ..foundation import usage_error


def parse_base(rest):
    if not rest:
        return None
    if len(rest) == 2 and rest[0] == "--base" and rest[1]:
        return rest[1]
    if len(rest) == 1 and rest[0].startswith("--base=") and rest[0] != "--base=":
        return rest[0][len("--base="):]
    usage_error(f"check-specs: unexpected arguments {' '.join(rest)}; "
                "expected --base <ref>")


def parse_sync(rest):
    """(check, release, base) of `sync` arguments (SAU-060)."""
    check = release = False
    base, i = None, 0
    while i < len(rest):
        a = rest[i]
        if a == "--check":
            if check:
                usage_error("sync: --check given twice")
            check = True
        elif a == "--release":
            if release:
                usage_error("sync: --release given twice")
            release = True
        elif a == "--base" or a.startswith("--base="):
            if base is not None:
                usage_error("sync: --base given twice")
            if a == "--base":
                i += 1
                base = rest[i] if i < len(rest) else ""
            else:
                base = a[len("--base="):]
            if not base:
                usage_error("sync: --base needs a ref")
        else:
            usage_error(f"unknown command or arguments: sync {' '.join(rest)}")
        i += 1
    if release and not check:
        usage_error("sync: --release needs --check")
    if base is not None and not check:
        usage_error("sync: --base needs --check")
    return check, release, base


def parse_charts(rest):
    """True for `--check` of model-charts."""
    if rest not in ([], ["--check"]):
        usage_error(f"model-charts: unexpected arguments {' '.join(rest)}; "
                    "expected --check or nothing")
    return bool(rest)


def split_operands(rest):
    """Split arguments at the first `--`: (options, operands). Before `--`,
    tokens not starting with '-' are operands too."""
    if "--" in rest:
        i = rest.index("--")
        before, after = rest[:i], rest[i + 1:]
    else:
        before, after = rest, []
    opts = [a for a in before if a.startswith("-")]
    return opts, [a for a in before if not a.startswith("-")] + after
