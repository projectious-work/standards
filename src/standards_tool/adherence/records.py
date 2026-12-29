# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Records in the message of one change, and their sum over many."""
import re
from collections import Counter

CAUSES = ("not-offered", "left-out", "direct", "description", "overlooked")
FINDERS = ("check", "review", "later")
SKILL_LINE = re.compile(rf"Skill: ([a-z0-9-]{{1,64}})(?: missed: ({'|'.join(CAUSES)}))?")
FINDING_LINE = re.compile(
    rf"Finding: ([A-Z]{{2,4}}(?:-[A-Z]{{1,4}})?-[0-9]{{3}}) ({'|'.join(FINDERS)})")


class Tally:
    """Counts over all changes. In one change, each thing counts once."""

    def __init__(self):
        self.changes = self.recorded = 0
        self.used, self.missed, self.causes = Counter(), Counter(), Counter()
        self.rules, self.skipped = Counter(), Counter()
        self.unreadable = []   # (commit, line number)

    def add(self, commit, message, skipped):
        used, missed, found = set(), {}, set()
        for number, line in enumerate(message.replace("\r\n", "\n").split("\n"), 1):
            if not line.startswith(("Skill: ", "Finding: ")):
                continue
            skill, finding = SKILL_LINE.fullmatch(line), FINDING_LINE.fullmatch(line)
            if finding:
                found.add(finding.groups())
            elif skill and skill[2]:
                missed.setdefault(skill[1], set()).add(skill[2])
            elif skill:
                used.add(skill[1])
            else:
                self.unreadable.append((commit, number))
        self.changes += 1
        self.recorded += bool(used or missed or found)
        self.used.update(used)
        for name in missed.keys() - used:
            self.missed[name] += 1
            self.causes[name, min(missed[name], key=CAUSES.index)] += 1
        self.rules.update(found)
        self.skipped.update(set(skipped))

    def skills(self):
        """Names of the skills in the records, those named most first."""
        return sorted({*self.used, *self.missed},
                      key=lambda s: (-self.used[s] - self.missed[s], s))

    def why(self, skill):
        """'description 2, overlooked 1': the causes, the most frequent first."""
        found = [(c, self.causes[skill, c]) for c in CAUSES if self.causes[skill, c]]
        return ", ".join(f"{c} {n}" for c, n in sorted(found, key=lambda e: -e[1]))

    def broken(self):
        """[(rule, check, review, later)]: what a check does not find comes first."""
        rows = [(rule, *(self.rules[rule, place] for place in FINDERS))
                for rule in {rule for rule, _ in self.rules}]
        return sorted(rows, key=lambda r: (-r[2] - r[3], -r[1], r[0]))
