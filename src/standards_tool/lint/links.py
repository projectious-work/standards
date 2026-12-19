# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Relative links between standards."""
import re

from ..bundle import rel, standard_files
from ..foundation import anchors, line_of, read, split_code, strip_fences

LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def lint_links(bundle, problems):
    root, cache = bundle.resolve(), {}
    for path in standard_files(bundle):
        name = rel(bundle, path)
        prose, _ = split_code(strip_fences(read(path)))
        for m in LINK.finditer(prose):
            target = m.group(1)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:|^//", target):
                continue
            where = f"{name}:{line_of(prose, m.start())}"
            file_part, _, anchor = target.partition("#")
            dest = (path.parent / file_part).resolve() if file_part else path.resolve()
            if root not in dest.parents and dest != root:
                problems.append(f"{where}: link {target} leaves the standards "
                                "bundle; fix: link an absolute URL instead")
                continue
            if not dest.exists():
                problems.append(f"{where}: link {target} points to a missing "
                                "file; fix: correct the path")
                continue
            if anchor and dest.suffix == ".md":
                if dest not in cache:
                    cache[dest] = anchors(read(dest))
                if anchor not in cache[dest]:
                    problems.append(f"{where}: link {target} points to a "
                                    "missing heading; fix: use an existing "
                                    "heading's GitHub anchor")
