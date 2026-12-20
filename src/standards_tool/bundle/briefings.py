# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Title, briefing, and section list of one standard."""
import re

from ..foundation import fail, strip_fences

# Section names that every standard has or that carry no task-specific
# content; skills do not list them as sections to read.
BOILERPLATE_SECTIONS = {
    "Agent briefing", "Purpose and scope", "Purpose and applicability",
    "Purpose", "Retired rules", "Former rule IDs", "Authoritative references",
    "Relationship to other standards",
}


def title(path, text):
    m = re.search(r"^# (.+)$", text, re.M)
    if not m:
        fail(f"{path} has no '# ' title; add one as its first line")
    return m.group(1).strip()


def briefing_section(text):
    m = re.search(r"^## Agent briefing\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def briefing(src, name):
    if not src.has(name):
        fail(f"{name} not found; restore it or remove it from the manifest")
    body = briefing_section(src.read(name))
    if body is None:
        fail(f"{name} has no '## Agent briefing' section; add one")
    return "\n".join(l[2:] if l.startswith("> ") else l.lstrip(">")
                     for l in body.strip().splitlines())


def sections(text):
    """'## ' headings worth listing in a skill: boilerplate sections left out."""
    return [h for h in re.findall(r"^## (.+)$", strip_fences(text), re.M)
            if h.strip() not in BOILERPLATE_SECTIONS]
