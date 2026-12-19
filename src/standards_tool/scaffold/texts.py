# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Names, escaping, and templates' text."""
import re

KIND_NAMES = ("practice", "process", "layout", "interface", "policy",
              "always-on", "language")

KINDS_WITH_PLACEMENT = KIND_NAMES[:5]
FILE_RE = re.compile(r"[a-z0-9-]+\.md")
LANG_FILE_RE = re.compile(r"languages/[a-z0-9-]+\.md")
PREFIX_RE = re.compile(r"[A-Z]{2,4}")
LANG_PREFIX_RE = re.compile(r"LNG-[A-Z]{1,4}")
NAME_RE = re.compile(r"[a-z][a-z0-9-]*")
TEXT_MAX = 80
MD_SPECIAL = "\\`*_{}[]<>"
LINE_ENDS = "\n\r\v\f\x1c\x1d\x1e\x85  "
PLACEHOLDER_LICENCE = "{{decide: licence for this bundle's text}}"
PLACEHOLDER_SOURCE = "{{decide: repository URL of this bundle}}"


def md_escape(text):
    return "".join("\\" + c if c in MD_SPECIAL else c for c in text)


def toml_escape(text):
    """Text for a basic TOML string; `{{` is escaped too, so that user text
    never reads as a placeholder (SAU-035)."""
    return (text.replace("\\", "\\\\").replace('"', '\\"')
            .replace("{{", "\\u007b\\u007b"))


def one_line(text):
    """True for a non-empty single line of at most TEXT_MAX characters
    without control characters or undecodable bytes (lone surrogates)."""
    return (0 < len(text.strip()) and len(text) <= TEXT_MAX
            and not any(c in LINE_ENDS or ord(c) < 32 or ord(c) == 127
                        or 0xD800 <= ord(c) <= 0xDFFF for c in text))


def render(text, values):
    """Replace {{name}} for the given names in one pass, left to right; the
    replaced text is not scanned again (SAU-030)."""
    rx = re.compile(r"\{\{(" + "|".join(map(re.escape, values)) + r")\}\}")
    return rx.sub(lambda m: values[m.group(1)], text)
