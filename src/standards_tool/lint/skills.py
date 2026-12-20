# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Skill groups: size, descriptions, and listed files."""
import re

from ..bundle import DiskSrc, briefing_section, rel, standard_files
from ..foundation import MANIFEST, read, strip_fences


def words(text):
    return len(text.split())


def lint_skills(bundle, problems, m):
    """Always-on size: skill descriptions, briefing words, and the total of
    the always-on briefings and all descriptions (ABL-030, lint.always-on-size).
    The limits come from the manifest."""
    lim, descs = m.limits, m.descriptions()
    for skill, desc in descs:
        if words(desc) > lim["description_words"]:
            problems.append(f"{MANIFEST}: skill {skill} description has "
                            f"{words(desc)} words; fix: shorten it to at most "
                            f"{lim['description_words']} (ABL-030)")
        if "Not for" not in desc:
            problems.append(f"{MANIFEST}: skill {skill} description has no "
                            "'Not for ...' clause; fix: name when not to use "
                            "it and the skill to use instead (ABL-030)")
    always = 0
    listed = {f for _, f in m.always_on}
    for path in standard_files(bundle):
        name = rel(bundle, path)
        body = briefing_section(strip_fences(read(path)))
        if name == "README.md" or body is None:
            continue  # a missing briefing is reported by lint_briefings
        n = words(body.replace(">", " "))
        cap = (lim["long_briefing_words"] if name in m.long_briefing
               else lim["briefing_words"])
        if n > cap:
            problems.append(f"{name}: agent briefing has {n} words; fix: "
                            f"shorten it to at most {cap}")
        if name in listed:
            always += n
    total = always + sum(words(d) for _, d in descs)
    if total > lim["always_on_words"]:
        problems.append(f"always-on context has {total} words (always-on "
                        "briefings and skill descriptions); fix: shorten "
                        f"them to at most {lim['always_on_words']} in total")
    return total


def listed_files(bundle, m):
    """Bundle files that an always-on entry, a skill, a procedure, or an
    on-demand glob lists."""
    src, out = DiskSrc(bundle), set()
    out |= {f for _, f in m.always_on}
    for _, _, fs in m.skills:
        out |= set(fs)
    out |= {p[2] for p in m.procedures}
    for globs in m.on_demand.values():
        for g in globs:
            out |= set(src.glob(g))
    return out


def lint_unlisted(bundle, problems, m):
    """lint.unlisted-standard (SAU-056)."""
    listed = listed_files(bundle, m)
    for path in standard_files(bundle):
        name = rel(bundle, path)
        if name != "README.md" and name not in listed:
            problems.append(f"{name}: standard is in no skill, procedure, "
                            "on-demand, or always-on entry; fix: list it in "
                            f"standards/{MANIFEST}")


def lint_skill_refs(problems, m):
    """lint.skill-ref (SAU-057): `(s-x)` in a description names a skill."""
    known = set(m.skill_names())
    for skill, desc in m.descriptions():
        for ref in re.findall(r"\((s-[a-z0-9-]*)\)", desc):
            if ref not in known:
                problems.append(f"{MANIFEST}: skill {skill} description names "
                                f"({ref}), which is not a skill; fix: use an "
                                "existing skill name")
