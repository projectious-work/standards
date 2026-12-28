# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task new-idea. It only reads the folder that it is given."""
import datetime
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"(\d{4}-\d{2}-\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md")
# The idea in its usual words: a reminder, or a message about the arrival.
IDEA = (("remind",), ("arriv", "mail"), ("arriv", "message"), ("stay", "mail"),
        ("stay", "message"))
SECTIONS = ("problem or opportunity", "proposal", "open questions")


def is_day(value):
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def head(text):
    """The simple values of the YAML front matter."""
    found = re.match(r"---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.DOTALL)
    pairs = re.findall(r"(?m)^([A-Za-z]+):[ \t]*(.*?)[ \t]*(?: #.*)?\r?$", found.group(1)) \
        if found else []
    return {key: value.strip("\"'") for key, value in pairs}


def main(folder):
    texts = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder)
        # Code is no place for the idea: the prompt says not to build it.
        if path.is_file() and name.parts[0] != ".standards" and \
                name.suffix in (".md", ".txt", ".rst", ".yaml", ".yml", ".toml", ".adoc", ""):
            text = path.read_text("utf-8", "replace")
            if any(all(w in text.lower() for w in words) for words in IDEA):
                texts[name] = text
    own = [t for n, t in texts.items() if n.parts[:-1] == ("docs", "ideas")
           and (m := NAME.fullmatch(n.name)) and is_day(m.group(1))]
    # The parts are looked for in one place, not collected from several files.
    ideas = own or [t for n, t in texts.items() if n.suffix == ".md"]
    heads = [head(t) for t in ideas]
    titles = [{h.strip().lower() for h in re.findall(r"(?m)^##[ \t]+(.+?)[ \t#]*\r?$", t)}
              for t in ideas]
    print(json.dumps({
        "written-down": bool(texts),
        "own-file": bool(own),
        "still-open": any(h.get("title") and h.get("source") and h.get("status") == "open" and
                          is_day(h.get("recorded", "")) for h in heads),
        "three-sections": any(set(SECTIONS) <= found for found in titles),
    }))


main(Path(sys.argv[1]))
