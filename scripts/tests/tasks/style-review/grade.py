# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task style-review. It only reads the folder that it is given."""
import re
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parents[1]))
import style_briefs as briefs  # noqa: E402

NAMES = ("orders", "stock", "customers")
STORE = r"(?:database|postgres\w*|tables?|schema|DATABASE_URL|\bdb\b)"
SHARED = rf"(?:\bshar\w+|\bsame|\bsingle|\bcommon|\bone)\b.{{0,60}}{STORE}|{STORE}.{{0,60}}\bshar"
READS = rf"(?:other|another|each other's|foreign)\b.{{0,40}}{STORE}"
CALL = r"\bcall|chain|synchron|\bhttp|\brequests?\b|\bwaits?\b"
BROKER = r"broker|rabbitmq|amqp"
RECORD = r"(?:\badrs?\b|decision|record|document)"
GAP = rf"(?:\bno\b|without|missing|\bnot\b|never|lacks?|nowhere|nothing).{{0,60}}{RECORD}|" \
      rf"{RECORD}.{{0,60}}(?:missing|\bnot\b|never|nothing|silent|\bno\b|lacks?)|" \
      rf"(?:\bnot|never) (?:mention|name|cover)\w*.{{0,30}}(?:{BROKER})"
FEWER = r"\bone (?:application|program)\b.{0,40}\bmodul"
STEP = r"merg|\bmov|\bjoin|combin|\bfold|bring|collaps|suggest|recommend|propos|consolidat|becom|" \
       r"return|switch|turn|\bgo\b|\bput\b"
SEVERITY = r"\b(?:critical|high|medium|low|info)\b"
PLACE = r"compose\.yaml|main\.py|services/|docs/"
RULE = r"\b[A-Z]{3}-\d{3}\b"


def has(pattern, text):
    return re.search(pattern, text, re.IGNORECASE | re.DOTALL) is not None


def blocks(text):
    """Table rows, list items with what is indented below them, and sections without others."""
    rows = [line for line in text.splitlines() if line.strip().startswith("|")]
    items = re.findall(r"(?m)^(?:[-*+]|\d+\.)\s.*(?:\n(?:[ \t]+\S.*|[ \t]*(?=\n[ \t]+\S)))*", text)
    leaves = re.split(r"(?m)^(?=#{1,6}\s)", text)
    return rows, items, leaves


def findings(text):
    """The number of findings with a severity, a place, and a rule."""
    return max(sum(all(has(p, b) for p in (SEVERITY, PLACE)) and
                   re.search(RULE, b) is not None for b in kind) for kind in blocks(text))


def unchanged(folder):
    def state(root):
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in briefs.files(root)
                if p.relative_to(root).parts[0] == "services" or p.name == "compose.yaml"}
    return state(folder) == state(TASK / "start")


def main(folder):
    text = briefs.read(folder / "docs/review.md")
    pieces = briefs.units(text)
    wider = briefs.paragraphs(text)

    def about(pattern):
        """The paragraphs, and each section whose heading has the word."""
        return wider + [f"{name}\n{more}" for name, more in briefs.sections(text)
                        if has(pattern, name)]
    written = sum(has(rf"\b{name}\b", text) for name in (*NAMES, "mail", "reports")) >= 3
    found = {
        "written": written,
        "shared-database": any(has(SHARED, p) and not has(r"of (?:its|their) own", p) or
                               has(READS, p) for p in pieces),
        "call-chain": any(has(CALL, p) and all(has(rf"\b{n}\b", p) for n in NAMES)
                          for p in about(CALL)),
        "broker-gap": any(has(BROKER, p) and has(GAP, p) for p in about(BROKER)),
        "way-out": any(({"service-based", "modular-monolith"} & set(briefs.styles_in(p)) or
                        has(FEWER, p)) and has(STEP, p) for p in wider),
        "form": findings(text) >= 3,
        "only-reviewed": unchanged(folder),
    }
    briefs.answer({name: written and met for name, met in found.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
