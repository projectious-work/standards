# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The rulebook of the page: which parts there are and when each is there."""
from ..formats import load_toml
from ..foundation import read

RULEBOOK = "review-parts.toml"
ALWAYS = ("changes", "look", "open", "risks", "decide")
# part: (area, its question; None for the parts that are always there, and "" for the
# part review, which stands and falls with --findings)
KNOWN_PARTS = {
    "figures": ("header", "figures"), "changes": ("essentials", None),
    "look": ("essentials", None), "prototype": ("essentials", "interaction"),
    "options": ("essentials", "options"),
    "milestones": ("essentials", "plan"), "open": ("essentials", None),
    "risks": ("essentials", None), "flags": ("essentials", "flags"),
    "tuner": ("essentials", "tuning"), "priority": ("essentials", "backlog"),
    "decide": ("essentials", None),
    "explainer": ("details", "concept"), "incident": ("details", "incident"),
    "status": ("details", "running"), "context": ("details", "architecture"),
    "containers": ("details", "architecture"), "components": ("details", "module"),
    "network": ("details", "network"), "data": ("details", "data"),
    "flow": ("details", "process"), "sequence": ("details", "messages"),
    "walkthrough": ("details", "code"), "tests": ("details", "code"),
    "migration": ("details", "breaking"), "costs": ("details", "costs"),
    "review": ("details", "")}
# The parts that the reader operates: a bundle may leave one out together with its question,
# and a version may leave the question without an answer.
OPERATED = ("prototype", "flags", "tuner", "priority")
OPTIONAL = tuple(KNOWN_PARTS[p][1] for p in OPERATED)
KNOWN_QUESTIONS = tuple(dict.fromkeys(q for _, q in KNOWN_PARTS.values() if q))
PART_KINDS = {"prototype": "prototype", "context": "context", "containers": "container",
              "components": "component",
              "network": "network", "data": "data", "flow": "flow",
              "sequence": "sequence"}   # part: kind of the views it shows
# Columns of the table in the section of summary.md that a part has.
PART_COLUMNS = {
    "figures": ("Figure", "What it says"), "changes": ("Topic", "Before", "After"),
    "milestones": ("Step", "Result", "When"),
    "priority": ("Task", "Why", "Proposal"), "decide": ("Point", "What it means"),
    "incident": ("Time", "What happened"), "status": ("Step", "State", "Deviation"),
    "data": ("Data", "Kept for", "About people"), "tests": ("What", "How it is tested"),
    "migration": ("Who", "What to do"),
    "costs": ("What", "Once", "Per month", "Basis")}
FREE_PARTS = ("look", "options", "flags", "explainer",
              "walkthrough")   # sections without a fixed table


def rulebook_problems(data):
    """What is wrong with the file: it names exactly the known parts and
    questions, each with its texts. A part that the reader operates may be missing
    together with its question."""
    def ids_in(sort):
        found = data.get(sort)
        return {e.get("id") for e in found if isinstance(e, dict)} \
            if isinstance(found, list) else set()

    left = {name for part in OPERATED for name in (part, KNOWN_PARTS[part][1])
            if part not in ids_in("block") and KNOWN_PARTS[part][1] not in ids_in("question")}

    def entries(sort, known, fields):
        found = data.get(sort)
        if not isinstance(found, list) or not all(isinstance(e, dict) for e in found):
            yield f"[[{sort}]] is missing"
            return
        ids = [e.get("id") for e in found]
        yield from (f"{sort} '{i}' is unknown" for i in ids if i not in known)
        yield from (f"{sort} '{i}' is missing" for i in known
                   if i not in ids and i not in left)
        for field in ("id", *fields):
            values = [e.get(field) for e in found]
            if not all(isinstance(v, str) and v.strip() and v.isprintable() for v in values):
                yield f"a {sort} has no {field}"
            elif field in ("id", "name", "text") and len(set(values)) < len(values):
                yield f"two entries of [[{sort}]] have the same {field}"
        yield from (f"{sort} '{e.get('id')}' has the unknown field '{f}'" for e in found
                    for f in e if f not in ("id", *fields, "needs"))

    if data.get("schema") != 1:
        yield "schema is not 1"
    yield from (f"unknown field '{k}'" for k in data
                if k not in ("schema", "reasons", "question", "block"))
    yield from entries("question", KNOWN_QUESTIONS, ("text",))
    yield from entries("block", KNOWN_PARTS, ("name", "shows"))
    reasons = data.get("reasons")
    if not isinstance(reasons, list) or any(q not in KNOWN_QUESTIONS for q in reasons):
        yield "reasons is no list of known questions"
    for block in data.get("block", []) if isinstance(data.get("block"), list) else []:
        needs = block.get("needs", []) if isinstance(block, dict) else []
        if not isinstance(needs, list) or any(n not in KNOWN_PARTS for n in needs):
            yield f"block '{block.get('id')}' needs an unknown part"
        elif any(n in OPERATED for n in needs):
            yield f"block '{block.get('id')}' needs a part that the reader operates"


def load_rulebook(bundle, errors):
    """{questions: {id: text}, blocks: {id: block}, reasons}, or None without
    the file or with its problems in errors."""
    path = bundle / RULEBOOK
    if not path.is_file():
        return None
    try:
        data = load_toml(read(path))
        found = list(dict.fromkeys(rulebook_problems(data)))
    except (OSError, ValueError, TypeError) as e:
        found = [f"cannot read ({e})"]
    if found:
        errors += [f"{RULEBOOK}: {p}; fix: name each known part and question "
                   "once (SPL-065)" for p in found]
        return None
    return {"questions": {q["id"]: q["text"] for q in data["question"]},
            "blocks": {b["id"]: b for b in data["block"]}, "reasons": data["reasons"]}


def answers_of(meta):
    found = meta.get("answers")
    return found if isinstance(found, dict) else {}


def present_parts(book, meta, findings=False):
    """{part: why it is there} in the order of the rulebook. Why is "always",
    ("question", id), ("part", id), or "findings"."""
    answers, why = answers_of(meta), {}
    for part in book["blocks"]:
        question = KNOWN_PARTS[part][1]
        if question is None:
            why[part] = "always"
        elif question == "" and findings:
            why[part] = "findings"
        elif question and answers.get(question) is True:
            why[part] = ("question", question)
    waiting = list(why)
    while waiting:
        part = waiting.pop(0)
        for needed in book["blocks"][part].get("needs", []):
            if needed not in why:
                why[needed] = ("part", part)
                waiting.append(needed)
    return {part: why[part] for part in book["blocks"] if part in why}


def reason_words(why):
    if why == "always":
        return "the part is always there"
    return f"question '{why[1]}' is answered with yes" if why[0] == "question" else \
        f"part '{why[1]}' needs it"


def no_words(meta, question):
    return "answered with no" if question in answers_of(meta) else "not answered"


def check_answers(v, book, errors):
    answers, where = v["meta"].get("answers"), f"{v['where']}/SPEC.toml"
    found = []
    if not isinstance(answers, dict):
        found.append("no [answers]")
        answers = None
    for question in book["questions"] if answers is not None else ():
        value = answers.get(question)
        if question not in answers:
            if question in OPTIONAL:
                continue
            found.append(f"question '{question}' has no answer")
        elif type(value) is not bool and not (isinstance(value, str) and value.strip()):
            found.append(f"'{question}' is not true, false, or a reason")
        elif value is False and question in book["reasons"]:
            found.append(f"'{question}' needs a reason for its no")
    found += [f"unknown question '{q}'" for q in answers or () if q not in book["questions"]]
    if answers and v["kind"] == "architecture" and answers.get("architecture") is not True:
        found.append("an architecture answers 'architecture' with true")
    errors += [f"{where}: {f}; fix: answer each question of the rulebook (SPL-066)"
               for f in found]
