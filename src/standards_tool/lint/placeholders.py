# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Open {{decide: ...}} placeholders."""
import re, sys

from ..bundle import rel, standard_files
from ..foundation import MANIFEST, line_of, read, split_code, strip_fences

PLACEHOLDER = re.compile(r"\{\{decide: [^{}\n]+\}\}")
PLACEHOLDER_MAX_BYTES = 1_000_000

# A TOML string (group 1) or a comment; the first match at a position wins, so
# a `#` inside a string starts no comment and a quote in a comment no string.
TOML_STRING = re.compile(
    r'("""(?:\\.|[^\\])*?"{3,5}|' r"'''.*?'{3,5}|"
    r'"(?:\\.|[^"\\\n])*"|' r"'[^'\n]*')|#[^\n]*", re.S)


def toml_strings(text):
    """`text` with everything outside its quoted TOML strings blanked, line
    breaks kept. Strings stay as written: no escape is decoded."""
    out, pos = [], 0
    for hit in TOML_STRING.finditer(text):
        if hit.group(1) is not None:
            out += [re.sub(r"[^\n]", " ", text[pos:hit.start()]), hit.group(1)]
            pos = hit.end()
    return "".join(out)


def scan_placeholders(bundle):
    """[(bundle-relative file, line, question)] of every {{decide: ...}} in
    the standards of the bundle (prose only) and in the strings of its
    manifest, sorted by file and line."""
    found = []
    for path in [*standard_files(bundle), bundle / MANIFEST]:
        try:
            if path.stat().st_size > PLACEHOLDER_MAX_BYTES:
                continue
            text = read(path)
        except (OSError, UnicodeDecodeError):
            continue
        prose = (toml_strings(text) if path.name == MANIFEST
                 else split_code(strip_fences(text))[0])
        for hit in PLACEHOLDER.finditer(prose):
            found.append((rel(bundle, path), line_of(prose, hit.start()),
                          hit.group(0)[len("{{decide: "):-2]))
    return sorted(found, key=lambda f: (f[0], f[1]))


def report_placeholders(bundle, prefix, release):
    """Open items on stderr, or release findings on stdout. True when none
    block (always, without release)."""
    items = scan_placeholders(bundle)
    if release:
        for f, n, q in items:
            print(f"error: {prefix}{f}:{n}: placeholder remains: {q}; fix: "
                  "decide and replace it")
        return not items
    for f, n, q in items:
        print(f"warning: open item: {prefix}{f}:{n}: {q}", file=sys.stderr)
    return True
