# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Where a change touches a test or a check: a comparison of the text of each file
before and after. It names places and never says that something got weaker."""
import collections, json, re

from ..formats import load_toml
from ..foundation import printed

PLACE_KINDS = ("test removed", "test skipped", "fewer assertions", "test changed",
         "check settings changed", "finding suppressed", "not read")
FILE_BYTES = 1_000_000
SEARCHED = 1_000        # characters of a line in which patterns are searched
ITEMS, ITEM_LENGTH = 10, 100
INDENTED = ("python", "yaml", "ansible")   # languages in which indentation has a meaning
OUTSIDE_TESTS = "outside the named tests"
GROUP = re.compile(r"\s*[xf]?(?:describe|suite)\b")   # its table of cases is no test
COMMENT = re.compile(r"\s*//")
ACTION = re.compile(r"(\buses:\s*[^@\s]{1,200})@[^\s,}]+(?:\s+#.*)?")

Test = collections.namedtuple("Test", "name plain_name lines same_as skips assertions")
# plain_name: without the number of an equal name. same_as: the lines with the name replaced
# and the number of marks, to recognize a test that moved; a mark can be a part of the name.
Side = collections.namedtuple("Side", "tests rest rest_skips marks lines")


def width(line):
    return len(line) - len(line.lstrip())


def squeezed(lines, indented):
    """Lines without blank ones and without differences in white space; where
    indentation has a meaning, with the one relative to the first line."""
    if not indented:
        return [text for line in lines if (text := " ".join(line.split()))]
    lines = [line.expandtabs(4) for line in lines if line.strip()]
    first = width(lines[0]) if lines else 0
    return [f"{width(line) - first}|{' '.join(line.split())}" for line in lines]


class Patterns:
    """Line patterns with the results of one file: many files repeat their lines."""

    def __init__(self, patterns):
        self.patterns, self.known = patterns, {}

    def marks(self, line):
        """The texts of all matches in a line, in their order, equal ones at the same
        place once."""
        head = line[:SEARCHED]
        if head not in self.known:
            self.known[head] = [mark for _, mark in sorted(
                {(m.start(), m.group().strip()) for p in self.patterns for m in p.finditer(head)})
                if mark]
        return self.known[head]

    def match(self, line):
        """Whether one of the patterns is found, also with an empty text."""
        return any(p.search(line[:SEARCHED]) for p in self.patterns)


def attribute_start(lines, i, patterns, tests):
    """The first line of the attributes that stand directly above line i. A line that
    holds a test of its own ends them."""
    start, level = i, width(lines[i])
    while start > 0:
        k = start - 1
        if not patterns.match(lines[k]):   # the end of an attribute over several lines
            while k > 0 and (width(lines[k]) > level or (
                    k == start - 1 and lines[k].lstrip()[0] in ")]}")):
                k -= 1
            if k == start - 1 or width(lines[k]) != level or not patterns.match(lines[k]):
                break
        if any(p.search(lines[k][:SEARCHED]) for p in tests):
            break
        start = k
    return start


def test_end(lines, i):
    """The line after a test that begins at line i. A line at its own indentation
    belongs to it when it begins with a closing bracket or an opening brace."""
    level, end = width(lines[i]), i + 1
    for n in range(i + 1, len(lines)):
        text = lines[n].lstrip()
        here = len(lines[n]) - len(text)
        if here < level or (here == level and text[0] not in "{)}]"):
            break
        end = n + 1
    return end


class Tests:
    """Finds named tests with the patterns of the languages of a file."""

    def __init__(self, languages):
        self.rules = [(language["test"], Patterns(language["attribute"]),
                       Patterns(language["needed_attribute"])) for language in languages
                      if language["test"]]
        self.plain = set()   # lines in which no pattern was found

    def at(self, lines, i):
        """(name, first line with the attributes) if a named test begins at line i."""
        head = lines[i][:SEARCHED]
        if head in self.plain:
            return None
        self.plain.add(head)
        for patterns, attribute, needed in self.rules:
            for m in filter(None, (p.search(head) for p in patterns)):
                self.plain.discard(head)
                start = attribute_start(lines, i, attribute, patterns)
                if start < i and GROUP.match(lines[start]):
                    continue
                if not needed.patterns or any(map(needed.match, lines[start:i + 1])):
                    return " ".join(m["name"].split()), start
        return None


def analyzed(text, languages, anywhere):
    """What one state of a file holds."""
    lines = [line for line in text.replace("\r\n", "\n").split("\n") if line.strip()]
    indented = any(language["id"] in INDENTED for language in languages)
    skip, assertion, mute = (Patterns([p for language in languages for p in language[key]])
                             for key in ("skip", "assertion", "suppression"))
    mute.patterns += anywhere if languages else []
    tests, names, taken, i, end = {}, collections.Counter(), set(), 0, 0
    search = Tests(languages)
    while search.rules and i < len(lines):
        named = search.at(lines, i)
        if not named:
            i += 1
            continue
        name, start = named
        start, end = max(start, end), test_end(lines, i)
        # A comment above a test is not a part of it, also when it holds a mark.
        above = [n for n in range(start, i) if not COMMENT.match(lines[n])]
        own = [*(lines[n] for n in above), *lines[i:end]]
        plain = [*(lines[n] for n in above), lines[i].replace(name, "\0", 1), *lines[i + 1:end]]
        names[name] += 1
        key, skips = name if names[name] == 1 else f"{name} #{names[name]}", marks_of(own, skip)
        tests[key] = Test(key, name, squeezed(own, indented),
                          (*squeezed(plain, indented), sum(skips.values())), skips,
                          sum(bool(assertion.marks(line)) for line in own))
        taken.update(above, range(i, end))
        i = end
    rest = [line for n, line in enumerate(lines) if n not in taken]
    return Side(tests, squeezed(rest, indented), marks_of(rest, skip), marks_of(lines, mute),
                squeezed(lines, indented))


def marks_of(lines, patterns):
    return collections.Counter(mark for line in lines for mark in patterns.marks(line))


def more(before, after):
    """The marks that stand more often in `after`, in their order there."""
    return [mark for mark, n in after.items() if n > before.get(mark, 0)]


def lost(before, after):
    """Whether a line of `before` is missing in `after`, or stands there less often."""
    return bool(collections.Counter(before) - collections.Counter(after))


def detail_of(items):
    """The items as the record holds them: few, short, and on one line."""
    items = [printed(i) for i in dict.fromkeys(items)]
    short = [i if len(i) <= ITEM_LENGTH else i[:ITEM_LENGTH - 3] + "..." for i in items[:ITEMS]]
    if len(items) > ITEMS:
        short.append(f"and {len(items) - ITEMS} more")
    return ", ".join(short)


def settings_lines(text, languages):
    """The lines of a settings file; the version of an action does not count."""
    lines = text.replace("\r\n", "\n").split("\n")
    script = lines[0].startswith("#!") and "python" in lines[0]
    indented = script or any(language["id"] in INDENTED for language in languages)
    return squeezed([ACTION.sub(r"\1", line) for line in lines], indented)


def parts_of(text, row):
    """{part: value} of a file that holds more than checks; None if it does not parse."""
    if row["form"] == "lines":
        patterns = Patterns([re.compile(p) for p in row["parts"]])
        return {"changed lines": squeezed([line for line in text.split("\n")
                                           if patterns.match(line)], False)}
    try:
        data = (load_toml if row["form"] == "toml" else json.loads)(text or (
            "" if row["form"] == "toml" else "{}"))
    except (ValueError, RecursionError):
        return None
    parts = {}
    for part in row["parts"]:
        value = data
        for key in part.split("."):
            value = value.get(key) if isinstance(value, dict) else None
        parts[part] = value
    return parts


def equal(a, b):
    """Whether two values from a file are the same; True and 1 are not."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[key], b[key]) for key in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(equal, a, b))
    return a == b or (a != a and b != b)


def pairs(before, after):
    """(pairs, tests that are gone, new tests) of a file. Of several tests with one name,
    equal ones belong together, so that a new one in front changes nothing."""
    together, gone, arrived = [], list(before.values()), list(after.values())
    for key in (lambda t: (t.plain_name, *t.lines)), (lambda t: t.plain_name):
        waiting = collections.defaultdict(collections.deque)
        for test in arrived:
            waiting[key(test)].append(test)
        rest = []
        for test in gone:
            same = waiting[key(test)]
            if same:
                together.append((test, same.popleft()))
            else:
                rest.append(test)
        gone, left = rest, {id(t) for same in waiting.values() for t in same}
        arrived = [t for t in arrived if id(t) in left]
    return together, gone, arrived


def shared_items(before, after, row):
    """The parts for checks that differ."""
    old, new = parts_of(before or "", row), parts_of(after or "", row)
    try:
        if old is not None and new is not None:
            return [part for part in old if not equal(old[part], new[part])]
    except RecursionError:   # nested so deep that only the text can be compared
        pass
    old, new = (squeezed((text or "").split("\n"), False) for text in (before, after))
    return [] if old == new else ["not parsed"]


class Comparison:
    """Collects the places of a change, one file after the other. What moved between
    files is settled at the end."""

    def __init__(self, safeguards, entry_points=()):
        self.data, self.entry_points = safeguards, tuple(entry_points)
        self.items = collections.defaultdict(list)   # {(path, kind): [text]}
        self.gone, self.new = [], []                 # [(path, is test file, Test)]
        self.gone_files, self.new_files = [], []     # [(path, its lines)]

    def is_settings(self, path):
        return self.data.is_settings(path) or any(
            path.startswith(e) and "/" not in path[len(e):] for e in self.entry_points)

    def is_relevant(self, path):
        return bool(self.data.is_test(path) or self.is_settings(path)
                    or self.data.languages_of(path) or self.data.shared_of(path))

    def unreadable(self, path, existed, raws):
        """Whether a state of the file cannot be compared; notes it. Only size and
        encoding decide, never the time it takes."""
        if not existed and not self.data.languages_of(path):
            return False
        for raw in raws:
            cause = None
            if raw is not None and (raw is True or len(raw) > FILE_BYTES):
                cause = f"larger than {FILE_BYTES} bytes"
            elif raw is not None:
                try:
                    raw.decode("utf-8")
                except UnicodeDecodeError:
                    cause = "not UTF-8"
            if cause:
                self.items[path, "not read"].append(cause)
        return bool(self.items.get((path, "not read")))

    def add(self, path, before, after):
        """Compare a file. A state is its bytes, None if there is none, or True if it is
        too large to be read."""
        if self.unreadable(path, before is not None, (before, after)):
            return
        if after is True:   # a new file of no language: there is nothing to look for
            self.items[path, "check settings changed"] += ["added"] * self.is_settings(path)
            return
        languages = self.data.languages_of(path)
        old, new = (None if raw is None else raw.decode("utf-8", "replace")
                    for raw in (before, after))
        self.settings(path, old, new, languages)
        if languages or self.data.is_test(path):
            self.tests(path, *(None if text is None else analyzed(
                text, languages, self.data.anywhere) for text in (old, new)))

    def settings(self, path, old, new, languages):
        row = self.data.shared_of(path)
        if self.is_settings(path):
            if old is None or new is None:
                items = ["added" if old is None else "deleted"]
            else:
                items = ["changed"] * (settings_lines(old, languages)
                                       != settings_lines(new, languages))
        else:
            items = shared_items(old, new, row) if row else []
        self.items[path, "check settings changed"] += items

    def tests(self, path, old, new):
        is_test, none = self.data.is_test(path), Side({}, [], {}, {}, [])
        before, after = old or none, new or none
        self.items[path, "finding suppressed"] += [
            f"{mark} ({before.marks.get(mark, 0)} to {after.marks[mark]})"
            for mark in more(before.marks, after.marks)]
        together, gone, arrived = pairs(before.tests, after.tests)
        self.gone += [(path, is_test, test) for test in gone]
        self.new += [(path, is_test, test) for test in arrived]
        for one, other in together:
            self.same_test(path, one, other)
        if not is_test:
            return
        if new and new.rest_skips:
            self.items[path, "test skipped"] += [
                f"{OUTSIDE_TESTS}: {mark}" for mark in more(before.rest_skips, new.rest_skips)]
        if old and new:
            if old.tests and lost(old.rest, new.rest):
                self.items[path, "test changed"].append(f"lines {OUTSIDE_TESTS}")
            elif not old.tests and lost(old.lines, new.lines):
                self.items[path, "test changed"].append("lines of a file without named tests")
        elif old and not old.tests:
            self.gone_files.append((path, old.lines))
        elif new and not new.tests:
            self.new_files.append(new.lines)

    def same_test(self, path, old, new):
        self.items[path, "test skipped"] += [f"{new.name}: {mark}"
                                            for mark in more(old.skips, new.skips)]
        if new.assertions < old.assertions:
            self.items[path, "fewer assertions"].append(
                f"{new.name} ({old.assertions} to {new.assertions})")
        if lost(old.lines, new.lines):
            self.items[path, "test changed"].append(new.name)

    def places(self):
        """[(path, kind, detail)], sorted."""
        arrived = collections.defaultdict(list)
        for entry in self.new:
            arrived[entry[2].same_as].append(entry)
        moved = set()
        for path, was_test, test in self.gone:
            target = next((e for e in arrived[test.same_as] if e[1] or not was_test), None)
            if target:
                arrived[test.same_as].remove(target)
                moved.add((target[0], target[2].name))
            else:
                self.items[path, "test removed"].append(test.name)
        for path, _, test in self.new:
            if (path, test.name) not in moved:
                self.items[path, "test skipped"] += [f"{test.name}: {m}" for m in test.skips]
        for path, lines in self.gone_files:
            if lines in self.new_files:
                self.new_files.remove(lines)
            else:
                self.items[path, "test removed"].append("whole file")
        return [(path, kind, detail_of(items)) for (path, kind), items in sorted(
            self.items.items(), key=lambda e: (e[0][0], PLACE_KINDS.index(e[0][1]))) if items]
