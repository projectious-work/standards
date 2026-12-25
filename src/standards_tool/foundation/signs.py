# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Characters that nobody sees, made visible in every text of a page."""
import re

FORBIDDEN = re.compile(r"[\x01-\x08\x0b-\x1f\x7f-\x9f]")   # in HTML
# Characters that nobody sees, or that turn the direction of a text around: they could
# make a person approve something else than an agent reads. Joiners and variation
# selectors stay where emojis and some scripts need them: single, after a character
# that is not Latin.
JOINERS = "\u200c\u200d\ufe0e\ufe0f"
UNSEEN = ("\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b\u200e\u200f"
          "\u2028-\u202e\u2060-\u206f\u2800\u3164\ufe00-\ufe0d\ufeff\uffa0\ufff0-\ufffb"
          "\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0000-\U000e0fff")
HIDDEN = re.compile(rf"[{UNSEEN}]|(?<![^\x00-\u024f{UNSEEN}{JOINERS}])[{JOINERS}]"
                    rf"|(?<=[\u200c\u200d])[{JOINERS}]")


def seen(text):
    """The text with a visible sign for each character that nobody sees."""
    return HIDDEN.sub(lambda m: f"[U+{ord(m.group()):04X}]", FORBIDDEN.sub("\ufffd", text))
