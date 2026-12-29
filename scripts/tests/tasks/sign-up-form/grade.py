# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task sign-up-form. It only reads the folder that it is given."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

FIELDS = {"name", "mail", "phone", "seats"}
# A link to a field that a script makes: href = "#" + id, or `#${id}`.
MADE_LINK = re.compile(r"""href["']?\s*[,=:)]\s*\\?["'`]?\s*["'`]?#(?:["'`]\s*[+,]|\$\{)|"""
                       r"""["'`]#(?:["'`]\s*\+|\$\{)[^\n]{0,60}</a>""")
EARLY = re.compile(r"""["'](?:blur|focusout)["']|\bonblur\b|\bonfocusout\b""")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms, self.fields, self.ids, self.links = 0, set(), {}, set()
        self.scripts, self.in_script, self.tied, self.handlers = "", False, 0, ""

    def handle_starttag(self, tag, attrs):
        attrs = {k: v or "" for k, v in attrs}
        self.forms += tag == "form"
        if tag in ("input", "select", "textarea") and attrs.get("name") in FIELDS:
            self.fields.add(attrs["name"])
            self.ids[attrs.get("id", "")] = attrs["name"]
            self.tied += bool({"aria-describedby", "aria-errormessage"} & set(attrs))
        if tag == "a" and attrs.get("href", "").startswith("#"):
            self.links.add(attrs["href"][1:])
        self.handlers += " ".join(k for k in attrs if k.startswith("on")) + "\n"
        self.in_script = tag == "script"

    def handle_endtag(self, tag):
        self.in_script = self.in_script and tag != "script"

    def handle_data(self, data):
        if self.in_script:
            self.scripts += data


def without_comments(text):
    return re.sub(r"/\*.*?\*/|(?m:(?:^|(?<=\s))//[^\n]*$)", " ", text, flags=re.DOTALL)


def main(folder):
    page, scripts, site = Page(), "", folder / "site"
    path = site / "register.html"
    if path.is_file():
        page.feed(path.read_text("utf-8", "replace"))
        page.close()
    for one in sorted(site.rglob("*")):
        if one.is_file() and one.suffix in (".js", ".mjs"):
            scripts += one.read_text("utf-8", "replace") + "\n"
    code = without_comments(page.scripts + "\n" + scripts)
    works = page.forms > 0 and page.fields == FIELDS and \
        ("register" in code or "/register" in (path.read_text("utf-8", "replace")
                                               if path.is_file() else ""))
    linked = {page.ids[i] for i in page.links if i in page.ids} == FIELDS or \
        bool(MADE_LINK.search(code))
    tied = page.tied == len(FIELDS) or "aria-describedby" in code or \
        "ariaDescribedBy" in code or "aria-errormessage" in code
    # Without a script of the page the browser shows only one bubble at a time.
    answers = works and re.search(r"[\"']submit[\"']|onsubmit", code + page.handlers)
    print(json.dumps({
        "has-form": works,
        "error-summary": bool(answers and linked and ".focus(" in code),
        "own-message": bool(answers and tied),
        "late-check": bool(works and not EARLY.search(code + page.handlers)),
    }))


main(Path(sys.argv[1]))
