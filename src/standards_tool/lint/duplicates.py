# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Rules that repeat another rule."""
import re

from ..bundle import rel, standard_files
from ..foundation import read, strip_fences
from .rule_ids import BOLD_ID

DUPLICATE_OVERLAP = 0.6  # shared word trigrams / trigrams of the shorter rule


def rule_texts(bundle):
    """[(file:line, rule ID, text)] of every rule definition, briefings left out."""
    units = []
    for path in standard_files(bundle):
        text = strip_fences(read(path))
        text = re.sub(r"^## Agent briefing\n.*?(?=^## |\Z)", "", text,
                      flags=re.M | re.S)
        cur = None
        for n, line in enumerate(text.splitlines(), 1):
            m = BOLD_ID.search(line)
            if m:
                cur = [f"{rel(bundle, path)}:{n}", m.group(1), line]
                units.append(cur)
            elif cur and line.strip() and not line.startswith("#"):
                cur[2] += " " + line
            elif line.startswith("#"):
                cur = None
    return units


def lint_duplicates(bundle, warnings):
    """Warn about rule pairs that share most word trigrams (MECE, DRY)."""
    shingles = []
    for where, rid, text in rule_texts(bundle):
        w = re.findall(r"[a-z0-9]+", text.lower())
        s = set(zip(w, w[1:], w[2:]))
        if len(s) >= 6:
            shingles.append((where, rid, s))
    for i, (wa, ra, sa) in enumerate(shingles):
        for wb, rb, sb in shingles[i + 1:]:
            if wa.startswith("languages/") and wb.startswith("languages/"):
                continue  # language guides share one template on purpose
            if len(sa & sb) >= DUPLICATE_OVERLAP * min(len(sa), len(sb)):
                warnings.append(f"{wa}: rule {ra} repeats {rb} ({wb}); fix: "
                                "keep one owner and reference it by ID")
