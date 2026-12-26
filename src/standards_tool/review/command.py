# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command spec-page."""
import re, sys
from pathlib import Path

from ..foundation import finding_exit, qualify, read, shown, usage_error
from ..repository import writing_language
from ..specs import load_reviewed, load_rulebook
from ..theme import load_theme
from .page import Page, review_html
from .translation import translated_summary

VERSION_NAME = re.compile(r"([a-z0-9]+(?:-[a-z0-9]+)*)@v([1-9][0-9]{0,8})")
TRANSLATION_ARGUMENT = re.compile(rf"({VERSION_NAME.pattern}):([^:=]+)=(.+)", re.S)
LANGUAGE_TAG = re.compile(
    r"[a-z]{2,8}(-[a-z]{3}){0,3}(-[a-z]{4})?(-([a-z]{2}|[0-9]{3}))?"
    r"(-([a-z0-9]{5,8}|[0-9][a-z0-9]{3}))*(-[0-9a-wy-z](-[a-z0-9]{2,8})+)*"
    r"(-x(-[a-z0-9]{1,8})+)?|x(-[a-z0-9]{1,8})+", re.I)


def parse_page(rest):
    """([(slug, n)], findings file or None, {(slug, n): (language, file)}, hosted)."""
    expected = "expected <slug>@v<N>... [--findings <file>] " \
        "[--translation <slug>@v<N>:<language>=<file>]... [--hosted]"

    def wrong(cause):
        usage_error(f"spec-page: {cause}; {expected}")

    versions, findings, translations, hosted, i = [], None, {}, False, 0
    while i < len(rest):
        option, joined, value = rest[i].partition("=")
        i += 1
        if rest[i - 1] == "--hosted":
            if hosted:
                wrong("--hosted given twice")
            hosted = True
            continue
        if option == "--hosted":
            wrong("--hosted takes no value")
        if option not in ("--findings", "--translation"):
            m = VERSION_NAME.fullmatch(rest[i - 1])
            if not m:
                wrong(f"unexpected argument {shown(rest[i - 1])}")
            key = m.group(1), int(m.group(2))
            if key in versions:
                wrong(f"{rest[i - 1]} is named twice")
            versions.append(key)
            continue
        if not joined:
            value = rest[i] if i < len(rest) else ""
            i += 1
        if not value:
            wrong(f"{option} needs a value")
        if option == "--findings":
            if findings is not None:
                wrong("--findings given twice")
            findings = value
            continue
        m = TRANSLATION_ARGUMENT.fullmatch(value)
        if not m:
            wrong(f"cannot read --translation {shown(value)}")
        key = m.group(2), int(m.group(3))
        if not LANGUAGE_TAG.fullmatch(m.group(4)):
            wrong(f"{shown(m.group(4))} is no language tag")
        if key in translations:
            wrong(f"two translations of {m.group(1)}")
        translations[key] = m.group(4), m.group(5)
    if not versions:
        wrong("no version named")
    for slug, n in translations:
        if (slug, n) not in versions:
            wrong(f"translation of {slug}@v{n}, which is not named")
    return versions, findings, translations, hosted


def named_text(name):
    """The text of a file that the caller names."""
    try:
        if Path(name).is_file():
            return read(Path(name))
    except (OSError, ValueError):
        pass
    finding_exit([f"spec-page: cannot read {shown(name)}; fix: name a readable UTF-8 "
                  "file"])


def cmd_spec_page(root, bundle, rest):
    """Print the page for the approval of the named versions."""
    names, findings_file, translations, hosted = parse_page(rest)
    versions, errors, found = [], [], []
    book = load_rulebook(bundle, found)
    errors += qualify(found, f"{bundle.name}/")
    theme = load_theme(root, bundle, errors)
    if errors:
        finding_exit(errors)
    for data, file in ((book, "review-parts.toml"), (theme, "theme.toml")):
        if data is None:
            finding_exit([f"spec-page: standards/{file} is missing in this bundle; fix: "
                          "add the file"])
    for slug, n in names:
        found = []
        version = load_reviewed(root, book, slug, n, found)
        if version is None and not found:
            found = [f"spec-page: {slug}@v{n} does not exist; fix: name a version in "
                     "docs/specs/"]
        errors += [f for f in found if f not in errors]
        versions.append(version)
    if errors:
        finding_exit(errors)
    findings = named_text(findings_file) if findings_file is not None else None
    for key, version in zip(names, versions):
        version["translation"] = None
        if key in translations:
            language, file = translations[key]
            try:
                version["translation"] = {
                    **translated_summary(named_text(file), version, book), "language": language}
            except ValueError as e:
                finding_exit([f"spec-page: {shown(file)}: {e}; fix: translate summary.md "
                              "section by section and keep its images and citations"])
    page = review_html(Page(versions, findings, writing_language(root), book, theme, hosted))
    sys.stdout.flush()
    sys.stdout.buffer.write(page.encode("utf-8", "replace"))
    sys.stdout.buffer.flush()
