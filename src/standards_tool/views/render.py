# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Text of the generated skills and the AGENTS.md block."""
import re
from pathlib import Path

from ..bundle import briefing, sections, title
from ..foundation import fail, read

LEGACY_BLOCK = re.compile(r"<!-- BEGIN ALWAYS_ON\b.*?<!-- END ALWAYS_ON -->\n?", re.S)


BLOCK_END = "end of the AGENTS.md block"   # key of `notes` in expected_outputs


def skill_text(src, prefix, m, skill, desc, files, notes=()):
    parts = [f"---\nname: {skill}\ndescription: {desc}\n---\n",
             f"# {skill}\n", m.generated + "\n",
             "Binding company standard. The rules below are the summary; the "
             "linked file is authoritative. Read only the section the task "
             "needs.\n"]
    for f in files:
        if not src.has(f):
            fail(f"{f} not found; restore it or remove it from the manifest")
        text = src.read(f)
        parts.append(f"## {title(f, text)}\n")
        parts.append(briefing(src, f).strip() + "\n")
        if f in notes:
            parts.append(notes[f] + "\n")
        parts.append(f"Full standard: `{prefix}{f}`. Sections:\n")
        parts.append("\n".join(f"- {s}" for s in sections(text)) + "\n")
    extra = sorted({p for g in m.on_demand.get(skill, []) for p in src.glob(g)})
    if extra:
        parts.append("## Read on demand\n")
        parts.append("Read only the file the task needs:\n")
        parts.append("\n".join(
            f"- {title(p, src.read(p))}: `{prefix}{p}`" for p in extra) + "\n")
    return "\n".join(parts)


def block_text(src, prefix, m, version, consumer, notes):
    if consumer:
        intro = (f"{m.title} {version} from <{m.source}>, vendored in "
                 f"`{prefix}` (license: `{prefix}README.md`). `s-*` "
                 "skills load on demand; the full standard they name is "
                 f"authoritative. *Italic* terms are [Semantic Anchors]({m.catalog}): "
                 "canonical meaning applies; standards state only deviations. "
                 f"Never edit `{prefix}`, the skills, or this block; run "
                 f"`python3 {prefix}standards.py check`.")
    else:
        intro = ("Generated from `standards/` by `scripts/standards.py sync`; "
                 "`s-*` skills load on demand. *Italic* terms are "
                 f"[Semantic Anchors]({m.catalog}): canonical meaning applies; "
                 "standards state only deviations.")
    lines = [m.begin, "", intro, ""]
    for heading, f in m.always_on:
        lines += [f"### Always on: {heading}", "",
                  briefing(src, f).strip(), *([notes[f]] if f in notes else []),
                  f"Details: `{prefix}{f}`.", ""]
    if BLOCK_END in notes:
        lines += [notes[BLOCK_END], ""]
    lines.append(m.end)
    return "\n".join(lines) + "\n"


def agents_text(agents_path, block, m):
    text = read(agents_path) if agents_path.exists() else "# AGENTS.md\n"
    text = LEGACY_BLOCK.sub("", text)
    nb, ne = text.count(m.begin), text.count(m.end)
    if nb == 0 and ne == 0:
        return text.rstrip("\n") + f"\n\n## {m.title}\n\n" + block
    if nb != 1 or ne != 1:
        fail(f"{agents_path}: {m.marker} markers must appear once each; "
             "remove the extra markers")
    if text.index(m.end) < text.index(m.begin):
        fail(f"{agents_path}: {m.marker} END marker comes before BEGIN; "
             "swap them")
    pre, rest = text.split(m.begin)
    _, post = rest.split(m.end, 1)
    return pre + block.rstrip("\n") + post


MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")


def unlink(text, prefix):
    """Rewrite relative Markdown links for a skill file, which lives outside
    the bundle: a link to a file becomes its text and the bundle path, a link
    to an anchor becomes its text. Absolute URLs stay links."""
    def repl(m):
        label, target = m.groups()
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            return m.group(0)
        if target.startswith("#"):
            return label
        return f"{label} (`{prefix}{target}`)"
    return MD_LINK.sub(repl, text)


def procedure_text(src, prefix, m, skill, desc, f, section, sub):
    if not src.has(f):
        fail(f"{f} not found; restore it or remove skill {skill} from the manifest")
    text = src.read(f)
    s = re.search(rf"^## {re.escape(section)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not s:
        fail(f"{f} has no '## {section}' section for skill {skill}")
    body = s.group(1)
    intro = re.split(r"^### ", body, maxsplit=1, flags=re.M)[0].strip()
    head = [f"---\nname: {skill}\ndescription: {desc}\n---\n",
            f"# {skill}\n", m.generated + "\n",
            f"Binding company procedure from `{prefix}{f}` ({section}). Follow "
            "the rules in order.\n",
            unlink(intro, prefix) + "\n"]
    if sub is None:
        rest = body[len(re.split(r"^### ", body, maxsplit=1, flags=re.M)[0]):]
        return "\n".join(head + ([unlink(rest.strip(), prefix) + "\n"]
                                 if rest.strip() else []))
    t = re.search(rf"^### {re.escape(sub)}\n(.*?)(?=^### |\Z)", body, re.M | re.S)
    if not t:
        fail(f"{f} has no '### {sub}' subsection for skill {skill}")
    return "\n".join(head + [f"## {sub}\n", unlink(t.group(1).strip(), prefix) + "\n"])


def expected_outputs(target, src, prefix, m, version, consumer, notes=None):
    """{path: text} of the views. `notes` maps a standard to a sentence that
    follows its briefing, and BLOCK_END to the last paragraph of the block."""
    out, notes = {}, notes or {}
    for skill, desc, files in m.skills:
        out[target / ".agents/skills" / skill / "SKILL.md"] = \
            skill_text(src, prefix, m, skill, desc, files, notes)
    for skill, desc, f, section, sub in m.procedures:
        out[target / ".agents/skills" / skill / "SKILL.md"] = \
            procedure_text(src, prefix, m, skill, desc, f, section, sub)
    out[target / "AGENTS.md"] = agents_text(
        target / "AGENTS.md", block_text(src, prefix, m, version, consumer, notes), m)
    return out


def link_dest(skill):
    return Path("../../.agents/skills") / skill
