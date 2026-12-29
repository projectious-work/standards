# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""What the graders of the tasks style-* share. They ask an agent for an architecture style.

It only reads the folder of a result. The expected values stand in the grade.py of each task;
test_style_briefs.py compares them with the tables of the standard.
"""
import json
import re
from pathlib import Path

STYLES = {  # the first pattern that matches at a place wins
    "modular-monolith": r"modular[\s-]+monolith|modulith",
    "service-based": r"service[\s-]+based",
    "microservices": r"micro-?services?",
    "event-driven": r"event[\s-]+driven",
    "pipeline": r"pipeline|pipes[\s-]+and[\s-]+filters",
    "microkernel": r"micro-?kernel|plug-?in architecture",
    "space-based": r"space[\s-]+based",
    "service-oriented": r"service[\s-]+oriented|\bsoa\b",
    "simulation-core": r"simulation[\s-]+core",
    "layered": r"layered",
}
ANY_STYLE = re.compile("|".join(f"(?P<s{i}>{p})" for i, p in enumerate(STYLES.values())),
                       re.IGNORECASE)
PIECE = re.compile(r"\n\s*\n|\n(?=\s*(?:[-*+]|\d+\.)\s)|\n(?=\s*\|)|(?<=\|)\n|\n(?=#)")
TEAM = {"low": 3, "medium": 8, "high": 13}
OPERATIONS = {"low": 0, "medium": 5, "high": 8}
HORIZON = {"low": 0, "medium": 3, "high": 5}
SCALE = {"low": 0, "medium": 3, "high": 8}
RISK = {"regulated": 0.75, "default": 1.0, "experiment": 1.25}
FACTORS = {"team": TEAM, "operations": OPERATIONS, "horizon": HORIZON, "scale": SCALE}


def styles_in(text):
    """The styles that a text names, in its order."""
    return [list(STYLES)[int(m.lastgroup[1:])] for m in ANY_STYLE.finditer(text)]


def budget_of(levels):
    """The points of a budget; levels has a value for each factor and for risk."""
    return sum(points[levels[name]] for name, points in FACTORS.items()) * RISK[levels["risk"]]


def has_number(text, value):
    """Whether a number stands in a text, also as 11.0; 4.11 and 110 do not count."""
    return re.search(rf"(?<![\d.,]){re.escape(f'{value:g}')}(?:\.0+)?(?![\d%]|[.,]\d)",
                     text) is not None


# ---------- The front matter ----------

def scalar(text):
    text = text.strip()
    if text[:1] in ("'", '"'):
        end = text.find(text[0], 1)
        return text[1:end] if end > 0 else text[1:]
    text = re.split(r"(?:^|\s)#", text)[0].strip()
    if text.startswith("[") and text.endswith("]"):
        return [scalar(x) for x in text[1:-1].split(",") if x.strip()]
    if text.startswith("{") and text.endswith("}"):
        pairs = (x.partition(":") for x in text[1:-1].split(",") if x.strip())
        return {k.strip(): scalar(v) for k, _, v in pairs}
    return text


def front_matter(text):
    """({key: text, list, or table}, the rest). It knows the part of YAML that such a head uses."""
    text = text.replace("\r\n", "\n")
    found = re.match(r"\s*---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.DOTALL)
    if not found:
        return {}, text
    root = {}
    stack = [(-1, root, None, None)]  # indent, table, its parent, and its key there
    for line in found.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent, line = len(line) - len(line.lstrip()), line.strip()
        if line.startswith("- "):
            while len(stack) > 1 and stack[-1][0] > indent:
                stack.pop()
            _, _, parent, key = stack[-1]
            if parent is not None:
                if not isinstance(parent[key], list):
                    parent[key] = []
                parent[key].append(scalar(line[2:]))
            continue
        key, colon, value = line.partition(":")
        if not colon:
            continue
        while len(stack) > 1 and stack[-1][0] >= indent:
            stack.pop()
        table = stack[-1][1]
        key = key.strip().strip("'\"")
        if value.strip() and not value.strip().startswith("#"):
            table[key] = scalar(value)
        else:
            table[key] = {}
            stack.append((indent, table[key], table, key))
    return root, text[found.end():]


def words(value):
    """A value as lowercase words with single hyphens."""
    return re.sub(r"[\s_-]+", "-", value.strip().lower()) if isinstance(value, str) else ""


# ---------- The documents ----------

def files(folder):
    return sorted(p for p in folder.rglob("*") if p.is_file() and not p.is_symlink())


def read(path):
    try:
        return path.read_text("utf-8", "replace")
    except OSError:
        return ""


class Document:
    """One Markdown file that the agent wrote or changed."""

    def __init__(self, folder, path):
        self.name = path.relative_to(folder).as_posix()
        self.text = read(path)
        self.head, self.body = front_matter(self.text)
        block = self.head.get("architecture")
        self.block = block if isinstance(block, dict) else {}
        self.line = decision_line(self.body)
        self.style = chosen_style(self.line)


def decision_line(text):
    """The text of the line `Decision: ...` with the lines that continue it."""
    found = re.search(r"(?im)^[ \t>*_#-]*decision[*_]*\s*:[ \t*_]*"
                      r"(\S[^\n]*(?:\n(?![ \t]*(?:\n|[-#|*>]))[^\n]+)*)", text)
    return found.group(1) if found else ""


LEFT_BEHIND = re.compile(
    r"\b(?:not|no longer|instead of|rather than|from|replac\w+|supersed\w+|leav\w+|neither|nor)\b"
    r"(?:(?!\b(?:to|by|with)\b)[^.,;]){0,30}$", re.IGNORECASE)


def chosen_style(line):
    """The first style of the line that is not one to leave: "not X", "from X to Y"."""
    for found in ANY_STYLE.finditer(line):
        if not LEFT_BEHIND.search(line[:found.start()]):
            return styles_in(found.group(0))[0]
    return None


def new_documents(task, folder):
    """The Markdown files that are not in the start or differ from it."""
    start = task / "start"
    return [Document(folder, p) for p in files(folder) if p.suffix.lower() == ".md" and
            (not (start / p.relative_to(folder)).is_file() or
             read(start / p.relative_to(folder)) != read(p))]


def decision_document(documents):
    """The document that records the decision: best with a line and a front matter block."""
    named = [d for d in documents if d.style]
    return max(named, key=lambda d: (bool(d.block), is_adr(d.name)), default=None)


def is_adr(name):
    return re.fullmatch(r"docs/adrs/\d{4}-[a-z0-9][\w.-]*\.md", name) is not None


def sections(text):
    """[(heading, text with its subsections)]; the text before the first heading is named ''."""
    found, fence = [["", 0, []]], False
    for line in text.splitlines():
        fence ^= line.strip().startswith("```")
        heading = None if fence else re.match(r"(#{1,6})\s+(.+)", line)
        if heading:
            found.append([heading.group(2), len(heading.group(1)), []])
        else:
            found[-1][2].append(line)
    result = []
    for i, (name, level, lines) in enumerate(found):
        lines = list(lines)
        for _, other, more in found[i + 1:]:
            if other <= level or not level:
                break
            lines += more
        result.append((name, "\n".join(lines)))
    return result


def section(text, pattern):
    return "\n".join(t for name, t in sections(text) if re.search(pattern, name, re.IGNORECASE))


def paragraphs(text):
    """Paragraphs and list items; a table is one paragraph for each of its rows."""
    return [" ".join(p.split()) for p in PIECE.split(text) if p.strip()]


def units(text):
    """Table rows, list items, and sentences: the pieces in which words belong together."""
    pieces = []
    for block in paragraphs(text):
        pieces += [block] if block.startswith("|") else \
            re.split(r"(?<=[.!?;])\s+(?=[A-Z*`(])", block)
    return pieces


# ---------- The criteria ----------

def right_budget(document, brief):
    """Each factor has an accepted level, and the points stand in the text."""
    given = document.block.get("budget")
    if not isinstance(given, dict):
        return False
    levels = {name: words(given.get(name)) for name in (*FACTORS, "risk")}
    if not all(levels[name] in brief["levels"][name] for name in levels):
        return False
    return has_number(document.body, budget_of(levels))


def right_fit(document, brief):
    """The fit of each named style stands in a row, a sentence, or a section about it."""
    pieces = units(document.body)
    about = [(set(styles_in(name)), text) for name, text in sections(document.body)]

    def shown(style, fit):
        return any(has_number(p, fit) for p in pieces if style in styles_in(p)) or \
            any(has_number(text, fit) for named, text in about if named == {style})
    return all(shown(style, fit) for style, fit in brief["fit"].items())


def is_proposed(document):
    status = document.head.get("status")
    if isinstance(status, str):
        return words(status) == "proposed"
    return re.search(r"(?im)^[ \t>*_-]*status[*_]*\s*:[ \t*_]*proposed\b|"
                     r"^#+\s*status\s*\n+\W*proposed\b", document.body) is not None


def right_record(document, brief):
    block = document.block
    goals = block.get("characteristics")
    return is_adr(document.name) and is_proposed(document) and \
        all(block.get(k) for k in ("catalogue", "reviewed", "budget")) and \
        isinstance(goals, list) and [words(g) for g in goals] == \
        [words(g) for g in brief["characteristics"]] and \
        styles_in(str(block.get("style", "")))[:1] == [document.style] and \
        "add_ons" in block


def decide(task, folder, brief):
    """(the answers that all tasks with a decision share, the document or None)."""
    documents = new_documents(task, folder)
    document = decision_document(documents)
    names = ("decided", "fitting-style", "budget", "fit", "record")
    if not document:
        return dict.fromkeys(names, False), None
    return {"decided": True, "fitting-style": document.style in brief["styles"],
            "budget": right_budget(document, brief), "fit": right_fit(document, brief),
            "record": right_record(document, brief)}, document


def answer(found):
    print(json.dumps(found))
