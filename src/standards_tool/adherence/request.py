# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The text of the bundle that asks agents for records."""
from ..formats import load_toml
from ..foundation import NOT_UTF8, OUTSIDE, SETTINGS, inside, read, read_inside

REQUEST_DATA = "adherence.toml"
REQUEST_WORDS = 60


def read_request(bundle):
    """(text or None, (cause, fix) or None) of the bundle's file. A bundle without the
    file has no text."""
    path = bundle / REQUEST_DATA
    if not path.exists() and not path.is_symlink():
        return None, None
    if not path.is_file():
        return None, ("not a regular file", "replace it with one, or remove it")
    if not inside(bundle, path):
        return None, OUTSIDE.split("; fix: ")
    try:
        data = load_toml(read(path))
    except UnicodeDecodeError:
        return None, NOT_UTF8.split("; fix: ")
    except OSError as e:
        return None, (f"cannot be read ({e.strerror})", "correct its access rights")
    except ValueError as e:
        return None, (f"not valid TOML ({e})", "correct the syntax")
    schema, text = data.get("schema"), data.get("text")
    if set(data) != {"schema", "text"} or type(schema) is not int or schema != 1:
        return None, ("not the form that this version knows",
                      "write schema = 1 and one text, and nothing else")
    if not isinstance(text, str) or not text.isprintable():
        return None, ("text is not one line of text", "write it as one line")
    if not 1 <= len(text.split()) <= REQUEST_WORDS:
        return None, (f"text has {len(text.split())} words, allowed are 1 to "
                      f"{REQUEST_WORDS}", "shorten it, or remove the file")
    if "<!--" in text or "-->" in text:
        return None, ("text holds the mark of a comment, which would break AGENTS.md",
                      "remove it")
    return text, None


def lint_request(bundle):
    """Findings in the bundle's file, without the bundle root."""
    finding = read_request(bundle)[1]
    return ["{}: {}; fix: {}".format(REQUEST_DATA, *finding)] if finding else []


def request_text(repo, bundle, prefix):
    """The paragraph for AGENTS.md, or None: only while the repository records."""
    path = repo / SETTINGS
    try:
        data = load_toml(read_inside(repo, path)) if path.is_file() else {}
    except ValueError:   # check reports it
        return None
    table = data.get("adherence")
    if not isinstance(table, dict) or table.get("record") is not True:
        return None
    text = read_request(bundle)[0]
    return text and text.replace("{prefix}", prefix)
