# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The files of a prototype and what they must not contain."""
import re
from html.parser import HTMLParser

PROTOTYPE_BYTES = 200000   # file, style, and script together
PROGRAM_TYPES = {"file": ("design/*.html",), "style": ("design/*.css",),
                 "script": ("design/*.js",)}
BANNED_ELEMENTS = ("script", "style", "link", "meta", "base", "title", "iframe", "frame",
                   "object", "embed", "template")
BANNED_TEXT = {"style": ("</style",), "script": ("</script", "<!--")}


class BannedMarkup(HTMLParser):
    """Collects the elements and attributes that the policy of the frame would block."""

    def __init__(self, text):
        super().__init__()
        self.found = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in BANNED_ELEMENTS:
            self.found.append(f"element '{tag}' is not allowed")
        self.found += [f"attribute '{name}' is not allowed" for name, _ in attrs
                       if name == "style" or name.startswith("on")]


def program_files(entry):
    """[(path, allowed types)] of the program of a prototype."""
    return [(entry[f], types) for f, types in PROGRAM_TYPES.items()
            if isinstance(entry.get(f), str)]


def program_texts(vdir, entry):
    """The files as [{field, path, text}]; text is None when it is not UTF-8. Line ends
    are those that a browser hashes."""
    found = []
    for field in PROGRAM_TYPES:
        if not isinstance(entry.get(field), str):
            continue
        try:
            text = (vdir / entry[field]).read_bytes().decode("utf-8-sig")
            text = re.sub(r"\r\n?", "\n", text).replace("\0", "\ufffd")
        except (OSError, UnicodeDecodeError):
            text = None
        found.append({"field": field, "path": entry[field], "text": text})
    return found


def program_problems(texts):
    """(path, cause) for each thing that a prototype may not contain."""
    for part in texts:
        text, path = part["text"], part["path"]
        if text is None:
            yield path, "not readable as UTF-8"
        elif part["field"] == "file":
            yield from ((path, cause) for cause in dict.fromkeys(BannedMarkup(text).found))
        else:
            yield from ((path, f"contains '{sign}'") for sign in BANNED_TEXT[part["field"]]
                        if sign in text.lower())
