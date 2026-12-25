# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests of the sample tasks for the choice of skills and of their grader."""
import contextlib, io, json, sys, tempfile, unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import skill_choice as sc


class SkillChoiceTest(unittest.TestCase):
    def setUp(self):
        self.skills, self.cases = sc.load_skills(), sc.load_cases()
        self.right = {str(i): c["expect"] for i, c in enumerate(self.cases, 1)}

    def test_every_skill_and_none_have_two_tasks(self):
        count = Counter(c["expect"] for c in self.cases)
        self.assertEqual(set(count), set(self.skills) | {sc.NONE},
                         "add tasks for a new skill to fixtures/skill-choice.toml")
        self.assertEqual([s for s, n in count.items() if n < 2], [])
        self.assertEqual(len({c["task"] for c in self.cases}), len(self.cases))

    def test_prompt_does_not_give_the_answers_away(self):
        text = sc.prompt(self.skills, self.cases)
        self.assertNotIn("expect", text.split("Tasks:")[1])
        for case in self.cases:
            self.assertIn(case["task"], text)
            self.assertNotRegex(case["task"], r"\bs-[a-z]")

    def test_order_is_fixed_and_does_not_group_by_skill(self):
        self.assertEqual(self.cases, sc.load_cases())
        order = [c["expect"] for c in self.cases]
        self.assertLess(sum(a == b for a, b in zip(order, order[1:])), 5)

    def test_grader_separates_good_from_bad_answers(self):
        """The control cases of ABL-055."""
        self.assertEqual(sc.grade(self.cases, self.right), [])
        self.assertEqual(len(sc.grade(self.cases, {})), len(self.cases))
        for name in list(self.skills) + [sc.NONE]:
            same = dict.fromkeys(self.right, name)
            right = sum(c["expect"] == name for c in self.cases)
            self.assertEqual(len(sc.grade(self.cases, same)), len(self.cases) - right)
        one_wrong = {**self.right, "3": "s-security"}
        self.assertEqual([m[0] for m in sc.grade(self.cases, one_wrong)], [3])

    def test_command_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for content, code in ((json.dumps(self.right), 0), ("{}", 1), ("[]", 2), ("x", 2)):
                path = Path(tmp) / "answers.json"
                path.write_text(content, "utf-8")
                with contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(sc.main(["grade", str(path)]), code, content)


if __name__ == "__main__":
    unittest.main()
