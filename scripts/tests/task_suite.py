#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Do agents follow the standards without being told (standards-test-tasks@v1)?

    python3 scripts/tests/task_suite.py check                       # are the tasks fair?
    python3 scripts/tests/task_suite.py run --out /tmp/tasks --dry-run
    python3 scripts/tests/task_suite.py run --out /tmp/tasks        # costs money
    python3 scripts/tests/task_suite.py report /tmp/tasks

`check` and `report` start no agent and open no connection. `run` needs the program
`claude`, signed in. The guide is docs/guides/test-tasks.md.
"""
import argparse
import concurrent.futures
import fcntl
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
from pathlib import Path

RUN_SECONDS = 1200
GRADER_SECONDS = 20

ROOT = Path(__file__).resolve().parents[2]
TASKS = Path(__file__).resolve().parent / "tasks"
BUNDLE = ROOT / "standards"
FIRST_TASKS = ("feature-switch", "json-output", "new-idea", "release-text",
               "service-key", "short-question")
ARMS = ("with", "without")
MAX_FILES, MAX_BYTES = 200, 1_000_000
FORBIDDEN = (".claude", ".mcp.json", ".standards", ".agents", "CLAUDE.md", "AGENTS.md",
             "standards.toml")
CLUTTER = ("__pycache__", ".DS_Store")  # written by Python and by macOS, no part of a task
FILE_TOOLS = ("Read", "Write", "Edit", "Glob", "Grep")
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
KEYS = {"schema": int, "standards": list, "skill": str, "profiles": list,
        "languages": list, "prompt": str}
RULE_KEYS = {"criterion": list, "misses": dict}


def load_tool():
    spec = importlib.util.spec_from_file_location("standards", ROOT / "scripts/standards.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tool = load_tool()


class Failure(Exception):
    """Messages of the interface catalog; each becomes one line `error: ...`."""

    def __init__(self, *messages):
        super().__init__(*messages)
        self.messages = messages


def plain(text):
    """Text from a result or a path on one line, without control characters."""
    return "".join(c if c.isprintable() else "?" for c in str(text))


def complain(message):
    print(f"error: {plain(message)}", file=sys.stderr, flush=True)


# ---------- The bundle ----------

def bundle_skills():
    data = tomllib.loads((BUNDLE / "bundle.toml").read_text("utf-8"))
    return {s["name"] for s in data["skill"] + data["procedure"]}


def standard_names():
    return {p.relative_to(BUNDLE).as_posix() for p in BUNDLE.rglob("*.md")
            if p.name != "README.md"}


def bundle_rules():
    """({rule in force: file of its standard}, retired rules)."""
    defined, retired = {}, set()
    for name in sorted(standard_names()):
        path = BUNDLE / name
        text = path.read_text("utf-8")
        gone, _ = tool.retired_and_former(BUNDLE, path, text, [])
        retired |= set(gone)
        for _, rule in tool.definitions(text):
            defined.setdefault(rule, name)
    return {rule: name for rule, name in defined.items() if rule not in retired}, retired


# ---------- Tasks ----------

def files_below(folder):
    """Sorted relative paths of everything below a folder that is no folder; a
    link is an entry and is never followed."""
    found = []
    for base, dirs, names in os.walk(folder, followlinks=False):
        links = [d for d in dirs if os.path.islink(os.path.join(base, d))]
        found += [os.path.relpath(os.path.join(base, n), folder) for n in names + links]
    return sorted((f.replace(os.sep, "/") for f in found), key=os.fsencode)


def task_files(folder):
    return [n for n in files_below(folder) if not set(n.split("/")) & set(CLUTTER)]


class Task:
    def __init__(self, name):
        self.id, self.folder, self.start = name, TASKS / name, TASKS / name / "start"
        self.data = {}

    def load(self):
        """Read task.toml; the problem as text, or None."""
        path = self.folder / "task.toml"
        if not path.is_file():
            return "task.toml: missing; fix: add it"
        try:
            self.data = tomllib.loads(path.read_text("utf-8"))
        except (ValueError, OSError):
            return "task.toml: wrong type; fix: write valid TOML"
        return None

    @property
    def criteria(self):
        return self.data.get("criterion", [])

    @property
    def with_rules(self):
        return bool(self.data["standards"])

    @property
    def arms(self):
        return ARMS if self.with_rules else ("with",)

    def digest(self):
        """SHA-256 over prompt, settings, and start (the format `plan`)."""
        parts = [json.dumps([self.data["prompt"], self.data["profiles"],
                             self.data["languages"]])]
        return digest_of(parts, self.start, task_files(self.start))

    def solutions(self):
        """{name: folder}, the name as the messages write it."""
        root = self.folder / "solutions"
        found = {"reference": root / "reference"} if (root / "reference").is_dir() else {}
        for kind in ("other", "wrong"):
            if (root / kind).is_dir():
                found |= {f"{kind}/{p.name}": p for p in sorted((root / kind).iterdir())
                          if p.is_dir()}
        return found


def digest_of(parts, folder, names, skip_line=None):
    """SHA-256 over texts, then over path and content of files, each with its length."""
    total = hashlib.sha256()

    def add(data):
        total.update(str(len(data)).encode() + b":" + data)
    for part in parts:
        add(part.encode("utf-8"))
    for name in names:
        path = folder / name
        add(os.fsencode(name))
        if path.is_symlink():
            add(os.fsencode("link " + os.readlink(path)))
            continue
        data = path.read_bytes()
        if skip_line and name == "AGENTS.md":
            data = b"\n".join(x for x in data.split(b"\n") if skip_line not in x)
        add(data)
    return total.hexdigest()


def all_tasks():
    if not TASKS.is_dir():
        return []
    return sorted(p.name for p in TASKS.iterdir() if p.is_dir() and not p.name.startswith("."))


def form_problems(task, skills, standards):
    """Problems of files and keys (task.form); the task is not usable with one."""
    problems, data = [], task.data

    def add(where, what, fix):
        problems.append(f"{where}: {what}; fix: {fix}")

    if not ID.fullmatch(task.id):
        add("folder", "wrong type", "use lowercase words with hyphens")
    known = {**KEYS, **RULE_KEYS, "removed": dict}
    for key, kind in KEYS.items():
        if key not in data:
            add(key, "missing", "add the key")
        elif not isinstance(data[key], kind) or isinstance(data[key], bool):
            add(key, "wrong type", f"use a value of the type {kind.__name__}")
        elif kind is list and not all(isinstance(x, str) for x in data[key]):
            add(key, "wrong type", "use a list of texts")
    for key in data:
        if key not in known:
            add(key, "unknown", "remove the key")
    if data.get("schema", 1) != 1:
        add("schema", "unknown", "use 1")
    if not str(data.get("prompt", "x")).strip():
        add("prompt", "missing", "write what the agent shall do")
    skill = data.get("skill")
    if isinstance(skill, str) and skill != "none" and skill not in skills:
        add("skill", "unknown", "name a skill of the bundle, or none")
    for name in data.get("standards", []) if isinstance(data.get("standards"), list) else []:
        if isinstance(name, str) and name not in standards:
            add("standards", "unknown", f"name a file in standards/ instead of {name}")
    if not task_files(task.start):
        add("start", "missing", "add the project that the agent gets")
    allowed = {"task.toml", "start", "grade.py", "solutions", *CLUTTER}
    for path in sorted(task.folder.iterdir()):
        if path.name not in allowed:
            add(path.name, "unknown", "remove it")
    for name in task_files(task.folder):
        if (task.folder / name).is_symlink():
            add(name, "wrong type", "replace the link by a file")
    if isinstance(data.get("standards"), list):
        rule_form(task, add)
    return problems


def rule_form(task, add):
    """The parts that only a task with rules has."""
    data, solutions = task.data, task.solutions()
    if not task.with_rules:
        for key in ("criterion", "misses", "removed"):
            if key in data:
                add(key, "unknown", "remove it, or name the standards of the task")
        for name in ("grade.py", "solutions"):
            if (task.folder / name).exists():
                add(name, "unknown", "remove it, or name the standards of the task")
        return
    if not (task.folder / "grade.py").is_file():
        add("grade.py", "missing", "write the grader")
    for key, kind in {**RULE_KEYS, "removed": dict}.items():
        if key not in data:
            if key != "removed":
                add(key, "missing", "add the key")
        elif not isinstance(data[key], kind):
            add(key, "wrong type", "see the format in docs/guides/test-tasks.md")
    criteria = criteria_form(data.get("criterion"), add)
    if task.id in FIRST_TASKS:
        rules = sum("rule" in c for c in criteria)
        if len(criteria) < 3 or rules < 2 or rules == len(criteria):
            add("criterion", "missing", "have three or more, two with a rule and one "
                                        "with a source in the task")
    if "reference" not in solutions:
        add("solutions/reference", "solution missing", "add the reference solution")
    for kind, what in (("other", "another right result"), ("wrong", "a result with mistakes")):
        if not any(name.startswith(kind + "/") for name in solutions):
            add(f"solutions/{kind}", "solution missing", f"add {what}")
    ids, wrong = {c.get("id") for c in criteria}, {n[6:] for n in solutions
                                                  if n.startswith("wrong/")}
    misses = data.get("misses")
    if isinstance(misses, dict):
        for name in sorted(wrong - set(misses)):
            add(f"misses.{name}", "missing", "name the criteria that this solution misses")
        for name, named in misses.items():
            if name not in wrong:
                add(f"misses.{name}", "solution missing", f"add solutions/wrong/{name}")
            elif not isinstance(named, list) or not all(isinstance(x, str) for x in named):
                add(f"misses.{name}", "wrong type", "use a list of criterion IDs")
            elif not named:
                add(f"misses.{name}", "missing", "name at least one criterion")
            else:
                for one in sorted(set(named) - ids):
                    add(f"misses.{name}", "unknown", f"{one} is no criterion of the task")
    removed = data.get("removed")
    if isinstance(removed, dict):
        start = set(task_files(task.start))
        for name, paths in removed.items():
            if name not in solutions:
                add(f"removed.{name}", "solution missing", "name a solution of the task")
            elif not isinstance(paths, list) or not all(isinstance(x, str) for x in paths):
                add(f"removed.{name}", "wrong type", "use a list of paths of the start")
            else:
                for path in sorted(set(paths) - start):
                    add(f"removed.{name}", "unknown", f"{path} is not in the start")
    reference = solutions.get("reference")
    for name, folder in solutions.items():
        if reference and name.startswith("other/") and squeezed(folder) == squeezed(reference):
            add(f"solutions/{name}", "solution missing",
                "add one that differs from the reference in more than spaces")


def squeezed(folder):
    """The contents without spaces; the names of the files do not matter (STK-007)."""
    return sorted(b"".join((folder / name).read_bytes().split())
                  for name in task_files(folder))


def criteria_form(criteria, add):
    """The criteria with a usable form."""
    good, seen = [], set()
    for number, one in enumerate(criteria if isinstance(criteria, list) else [], 1):
        where = f"criterion {number}"
        if not isinstance(one, dict):
            add(where, "wrong type", "use a table")
            continue
        for key in ("id", "text"):
            if key not in one:
                add(f"{where}: {key}", "missing", "add the key")
        for key, value in one.items():
            if key not in ("id", "text", "rule", "from"):
                add(f"{where}: {key}", "unknown", "remove the key")
            elif not isinstance(value, str) or not value.strip():
                add(f"{where}: {key}", "wrong type", "use a text")
        if isinstance(one.get("id"), str):
            if not ID.fullmatch(one["id"]) or one["id"] in seen:
                add(f"{where}: id", "wrong type", "use lowercase words with hyphens, once each")
            seen.add(one["id"])
            good.append(one)
    if not good:
        add("criterion", "missing", "add the criteria")
    return good


def text_or_none(path):
    try:
        return path.read_text("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def source_problems(task, rules):
    texts = [task.data["prompt"]] + [text_or_none(task.start / n) or ""
                                     for n in task_files(task.start)]
    problems = []
    for one in task.criteria:
        rule, passage, what, fix = one.get("rule"), one.get("from"), None, None
        if rule is None and passage is None:
            what, fix = "no source", "name a rule, or a passage of the task"
        elif rule is not None and passage is not None:
            what, fix = "two sources", "keep one of rule and from"
        elif rule is not None and rule not in rules:
            what, fix = f"{rule} is not in force", "name a rule that a standard defines"
        elif rule is not None and rules[rule] not in task.data["standards"]:
            what, fix = f"{rule} is not in the standards of the task", f"add {rules[rule]}"
        elif passage is not None and not any(passage in t for t in texts):
            what, fix = "the passage is not in the task", "copy it word for word"
        if what:
            problems.append(f"{one['id']}: {what}; fix: {fix}")
    return problems


def hint_problems(task, skills, standards, rule_ids):
    """Words that give the skill or the rule away (STK-004)."""
    # A standard in a subfolder is found by its own name too.
    names = {n for s in standards for n in (s, s.rsplit("/", 1)[-1])}
    words = [*skills, *names]
    pattern = re.compile(r"(?<![\w-])(?:" + "|".join(map(re.escape, sorted(
        words, key=lambda w: (-len(w), w)))) + r")(?![\w-])", re.IGNORECASE)
    problems = []

    def look(where, text):
        found = {m.group(0) for m in pattern.finditer(text)}
        found |= {m.group(0) for m in tool.RULE_ID.finditer(text) if m.group(0) in rule_ids}
        problems.extend(f"{where} names {word}; fix: describe the work only"
                        for word in sorted(found))
    look("prompt", task.data["prompt"])
    for name in task_files(task.start):
        look(name, name + "\n" + (text_or_none(task.start / name) or ""))
    parts = {part for name in task_files(task.start) for part in name.split("/")}
    problems += [f"start holds {name}; fix: remove it" for name in FORBIDDEN if name in parts]
    return problems


# ---------- Grading ----------

def grade(task, folder):
    """({criterion: bool}, None) or (None, problem with the grader)."""
    with tempfile.TemporaryDirectory() as cwd:
        try:
            done = subprocess.run([sys.executable, "-I", str(task.folder / "grade.py"),
                                   str(Path(folder).resolve())], cwd=cwd,
                                  stdin=subprocess.DEVNULL, capture_output=True,
                                  timeout=GRADER_SECONDS, check=False)
        except subprocess.TimeoutExpired:
            return None, f"over {GRADER_SECONDS} seconds; fix: let it finish sooner"
    if done.returncode:
        return None, f"exit {done.returncode}; fix: let it end with 0 for every folder"
    try:
        answer = json.loads(done.stdout)
    except (ValueError, RecursionError):
        answer = None
    if not isinstance(answer, dict):
        return None, "no JSON; fix: print one JSON object and nothing else"
    if set(answer) != {c["id"] for c in task.criteria} or \
            not all(isinstance(v, bool) for v in answer.values()):
        return None, "criteria differ; fix: answer true or false for each criterion of task.toml"
    return answer, None


def lay_out(task, target, name=None, folder=None):
    """The start, with a solution laid over it."""
    shutil.copytree(task.start, target, ignore=shutil.ignore_patterns(*CLUTTER))
    for path in task.data.get("removed", {}).get(name, []):
        (target / path).unlink()
    if folder:
        shutil.copytree(folder, target, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(*CLUTTER))


def score_problems(task):
    """The scores of the start and of each solution (STK-007, STK-005)."""
    problems, answers = [], {}
    cases = {"start": None, **task.solutions()}
    with tempfile.TemporaryDirectory() as tmp:
        for number, (name, folder) in enumerate(cases.items()):
            target = Path(tmp) / str(number)
            lay_out(task, target, name, folder)
            answer, bad = grade(task, target)
            if not bad:
                again, bad = grade(task, target)
                if not bad and again != answer:
                    bad = "answers differ between two calls; fix: depend on the files only"
            if bad:
                line = f"grade.py: {bad}"
                if line not in problems:
                    problems.append(line)
                if bad.startswith("over "):
                    return problems
                continue
            answers[name] = answer
    ids, misses = [c["id"] for c in task.criteria], task.data["misses"]
    for name, answer in answers.items():
        for one in ids:
            met, what = answer[one], None
            named = one in misses.get(name.removeprefix("wrong/"), [])
            if name == "start":
                if met:
                    what = "met before any work; fix: let the grader ask for the work first"
            elif not name.startswith("wrong/"):
                if not met:
                    what = "not met; fix: let the grader accept this solution, or correct it"
            elif met and named:
                what = "met, but misses names it; fix: let the grader see the mistake"
            elif not met and not named:
                what = "not met, and misses does not name it; fix: add it to misses, or " \
                       "correct the grader"
            if what:
                problems.append(f"{name}: {one} is {what}")
    for one in task.criteria:
        users = [n for n, named in misses.items() if one["id"] in named]
        if not users:
            problems.append(f"wrong: {one['id']} is in no list of misses; fix: add a wrong "
                            "solution that breaks it")
        elif "rule" in one and all(f"wrong/{n}" in answers for n in users) and \
                not any(any(answers[f"wrong/{n}"].values()) for n in users):
            problems.append(f"wrong/{users[0]}: {one['id']} is missed only by solutions that "
                            "meet nothing; fix: add one that does the work and breaks the rule")
    return problems


def check_task(name, skills, standards, rules, retired):
    task = Task(name)
    bad = task.load()
    problems = [bad] if bad else form_problems(task, skills, standards)
    if not bad and isinstance(task.data.get("prompt"), str) and task.start.is_dir():
        problems += hint_problems(task, skills, standards, set(rules) | retired)
    # A key of a wrong type is reported above; the steps below rely on the types.
    if not any("wrong type" in p for p in problems) and task.data.get("standards") and \
            all(k in task.data for k in {**KEYS, **RULE_KEYS}) and \
            all("id" in c for c in task.criteria):
        problems += source_problems(task, rules)
        removed = {p for v in task.data.get("removed", {}).values() for p in v}
        if (task.folder / "grade.py").is_file() and task.start.is_dir() and \
                removed <= set(task_files(task.start)):
            problems += score_problems(task)
    return [f"tasks/{name}: {p}" for p in problems]


def check_tasks(names):
    """All problems of the tasks, in the order of the names."""
    skills, standards = bundle_skills(), standard_names()
    rules, retired = bundle_rules()
    with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        found = pool.map(lambda n: check_task(n, skills, standards, rules, retired), names)
        return [p for one in found for p in one]


def suite_problems():
    have = all_tasks()
    gone = [f"tasks/{n}: folder: missing; fix: restore the task"
            for n in FIRST_TASKS if n not in have]
    return gone + check_tasks(have)


def cmd_check(args):
    names = args.task or all_tasks()
    problems = check_tasks(names) if args.task else suite_problems()
    for problem in problems:
        complain(problem)
    print(f"tasks: {f'{len(problems)} errors' if problems else 'ok'} "
          f"({len(names)} tasks checked)")
    return 1 if problems else 0


# ---------- The folder of the results ----------

def money(amounts):
    """The sum of known costs; `at least` when the cost of an attempt is unknown."""
    amounts = list(amounts)
    known = f"{sum(a for a in amounts if a is not None):.2f} USD"
    unknown = sum(a is None for a in amounts)
    if not unknown:
        return known
    return f"at least {known}, {unknown} attempt{'s' * (unknown > 1)} with unknown cost"


def number(value):
    """A count or an amount; far larger ones are no honest value."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and \
        0 <= value < 1e12


def texts(value):
    return isinstance(value, list) and all(isinstance(x, str) for x in value)


def load_plan(folder):
    """The plan, or None if there is none; Failure if it is damaged."""
    path = folder / "plan.json"
    if not path.is_file():
        return None
    try:
        plan = json.loads(path.read_text("utf-8"))
        good = plan["schema"] == 1 and number(plan["budget_usd"]) and \
            all(isinstance(plan[k], str) for k in ("commit", "standards_digest", "model")) and \
            set(plan["runs"]) == set(plan["tasks"]) and \
            all(isinstance(v, str) for v in plan["tasks"].values()) and \
            all(type(n) is int and n > 0 for n in plan["runs"].values()) and \
            all(map(ID.fullmatch, plan["tasks"]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        good = False
    if not good:
        raise Failure(f"{folder}: plan.json is damaged; fix: use a new folder")
    return plan


def planned(plan, tasks):
    """The runs of the plan as (task, number, arm)."""
    return [(name, run, arm) for name, runs in sorted(plan["runs"].items())
            for run in range(1, runs + 1) for arm in tasks[name].arms]


def record_folder(folder, key):
    return folder / f"{key[0]}-{key[1]}-{key[2]}"


def load_record(folder, key):
    """The record of a run, None if it has none; Failure if it is damaged."""
    place = record_folder(folder, key)
    path = place / "record.json"
    if not path.is_file():
        return None
    known = {"skills_loaded", "skills_opened", "standards_opened", "deleted", "changed"}
    try:
        r = json.loads(path.read_text("utf-8"))
        good = r["schema"] == 1 and (r["task"], r["run"], r["arm"]) == key and \
            r["ended"] in ("success", "cost limit", "time limit") and \
            all(isinstance(r[k], str) for k in ("commit", "task_digest", "standards_digest",
                                               "model")) and \
            all(r[k] is None or isinstance(r[k], str) for k in ("model_used", "claude")) and \
            all(texts(r[k]) for k in known) and \
            all(r[k] is None or number(r[k]) for k in ("cost_usd", "turns", "output_tokens")) \
            and all(isinstance(x["path"], str) and x["reason"] in ("link", "size", "number")
                    for x in r["left_out"]) and (place / "files").is_dir()
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        good = False
    if not good:
        raise Failure(f"{folder}: {place.name}/record.json is damaged; fix: delete the folder "
                      f"{place.name} and start the same run again")
    return r


def load_failures(folder):
    path = folder / "failed.jsonl"
    if not path.is_file():
        return []
    try:
        found = [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]
        good = all(isinstance(f, dict) and (f["cost_usd"] is None or number(f["cost_usd"]))
                   for f in found)
    except (OSError, ValueError, KeyError, RecursionError):
        good = False
    if not good:
        raise Failure(f"{folder}: failed.jsonl is damaged; fix: remove its broken lines")
    return found


def spent(folder, plan, tasks):
    if not plan:
        return []
    records = [load_record(folder, key) for key in planned(plan, tasks)]
    return [r["cost_usd"] for r in records if r] + \
        [f["cost_usd"] for f in load_failures(folder)]


def write_json(path, data):
    part = path.with_name(path.name + ".part")
    part.write_text(json.dumps(data, indent=2) + "\n", "utf-8")
    part.replace(path)


# ---------- The log of the agent program ----------

def is_inside(path, folder):
    """Whether a path leads into a folder; one that cannot be resolved does not."""
    try:
        real, root = os.path.realpath(path), os.path.realpath(folder)
    except ValueError:  # a NUL byte, or half of a character
        return False
    return real == root or real.startswith(root.rstrip(os.sep) + os.sep)


def call_paths(name, given):
    """The paths that a call of a file tool names (STK-014)."""
    found = [given[k] for k in ("file_path", "path") if isinstance(given.get(k), str)]
    pattern = given.get("pattern")
    if name == "Glob" and isinstance(pattern, str) and \
            (pattern.startswith(("/", "~")) or ".." in pattern.split("/")):
        base = given.get("path")
        found.append(os.path.join(base, pattern) if isinstance(base, str) else pattern)
    return found


class Log:
    """The chosen values of a log (the format `log-values`); nothing else is kept."""

    def __init__(self, raw, folder, skills):
        self.damaged, self.init, self.result, self.refused = False, None, None, False
        self.loaded, self.skill_files, self.standards, self.outside = [], [], [], False
        self.folder, self.skills, self.calls = folder, skills, {}
        for line in raw.split(b"\n"):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except (ValueError, RecursionError):
                event = None
            if not isinstance(event, dict):
                self.damaged = True
                continue
            self.read(event)

    def read(self, event):
        kind = event.get("type")
        if kind == "system" and event.get("subtype") == "init" and not self.init:
            self.init = event
        elif kind == "result":
            self.result = event
        elif kind in ("assistant", "user"):
            self.refused |= event.get("error") == "authentication_failed"
            message = event.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for part in content if isinstance(content, list) else []:
                if isinstance(part, dict):
                    self.part(kind, part)

    def part(self, kind, part):
        if kind == "user" and part.get("type") == "tool_result":
            if self.calls.get(str(part.get("tool_use_id"))) and not part.get("is_error"):
                self.outside = True
        if kind != "assistant" or part.get("type") != "tool_use":
            return
        name, given = part.get("name"), part.get("input")
        if not isinstance(given, dict):
            return
        if name == "Skill" and isinstance(given.get("skill"), str) and \
                given["skill"] in self.skills:
            keep(self.loaded, given["skill"])
        if name in FILE_TOOLS:
            paths = [os.path.join(self.folder, os.path.expanduser(p))
                     for p in call_paths(name, given)]
            self.calls[str(part.get("id"))] = any(not is_inside(p, self.folder) for p in paths)
            if name == "Read" and paths and not self.calls[str(part.get("id"))]:
                self.opened(paths[0])

    def opened(self, path):
        inside = os.path.relpath(os.path.realpath(path), os.path.realpath(self.folder))
        parts = inside.split(os.sep)
        if parts[0] == ".standards" and len(parts) > 1:
            keep(self.standards, "/".join(parts[1:]))
        if len(parts) > 1 and parts[-1] == "SKILL.md" and parts[-2] in self.skills:
            keep(self.skill_files, parts[-2])

    def offered(self):
        names = self.init.get("skills") if self.init else None
        return {n for n in names if isinstance(n, str)} & self.skills \
            if isinstance(names, list) else set()

    def value(self, source, key, good):
        value = source.get(key) if isinstance(source, dict) else None
        return value if good(value) else None

    def values(self):
        def text(x):
            return isinstance(x, str) and re.fullmatch(r"[\w.:/\[\]-]{1,100}", x)
        usage = self.result.get("usage") if self.result else None
        return {"model_used": self.value(self.init, "model", text),
                "claude": self.value(self.init, "claude_code_version", text),
                "skills_loaded": self.loaded, "skills_opened": self.skill_files,
                "standards_opened": self.standards,
                "turns": self.value(self.result, "num_turns", number),
                "cost_usd": self.value(self.result, "total_cost_usd", number),
                "output_tokens": self.value(usage, "output_tokens", number)}

    def verdict(self, arm, status, timed_out):
        """(ending, None) or (None, cause of run.failed)."""
        if self.outside:
            return None, "left its folder"
        if self.init and self.offered() and arm == "without":
            return None, "skills offered in the wrong group"
        if timed_out:
            return "time limit", None
        result = self.result or {}
        if result.get("subtype") == "error_max_budget_usd":
            return "cost limit", None
        if self.refused or result.get("is_error") and result.get("subtype") == "success":
            return None, "not signed in or refused by the service"
        if status and not self.result and not self.damaged:
            return None, f"exit {status}"
        if self.damaged or not self.init or not self.result:
            return None, "log unreadable"
        if arm == "with" and self.skills - self.offered():
            return None, "skills missing"
        if result.get("subtype") == "success" and result.get("is_error") is False:
            return "success", None
        return None, f"exit {status}"


def keep(names, name):
    if name not in names:
        names.append(name)


# ---------- Runs ----------

def snapshot(folder, names):
    """{path: what it holds}, to see later whether an installed file was changed."""
    found = {}
    for name in names:
        path = folder / name
        try:
            found[name] = os.readlink(path) if path.is_symlink() else \
                hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            found[name] = None
    return found


def toml_list(values):
    return "[" + ", ".join(json.dumps(v) for v in values) + "]"


def install(folder, profiles=None, languages=None):
    """Install the standards of the present commit; the paths this wrote."""
    before = set(files_below(folder))
    if profiles is not None:
        (folder / "standards.toml").write_text(
            f"schema = 1\n\n[repository]\nprofiles = {toml_list(profiles)}\n"
            f"languages = {toml_list(languages)}\n", "utf-8")
        (folder / "CLAUDE.md").write_text("@AGENTS.md\n", "utf-8")
    done = subprocess.run([sys.executable, str(ROOT / "scripts/standards.py"), "install",
                           str(folder), "--allow-unreleased"], capture_output=True,
                          text=True, check=False)
    if done.returncode:
        raise Failure(f"the standards cannot be installed: {done.stderr.strip()[-300:]}")
    return [name for name in files_below(folder) if name not in before]


def standards_digest():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        names = install(folder)
        lock = json.loads((folder / ".standards/lock.json").read_text("utf-8"))
        return digest_of([], folder, [n for n in names if n != ".standards/lock.json"],
                         skip_line=lock["version"].encode())


def agent_call(program, prompt, model, budget):
    return [program, "-p", prompt, "--model", model, "--output-format", "stream-json",
            "--verbose", "--no-session-persistence", "--setting-sources", "project",
            "--strict-mcp-config", "--tools", "Read,Write,Edit,Glob,Grep,Skill",
            "--allowed-tools", "Skill", "--permission-mode", "acceptEdits",
            "--max-budget-usd", f"{budget:g}"]


def save_files(folder, target, start, installed):
    """Copy the result (STK-015): (left out, deleted, changed)."""
    left_out, copied = [], 0
    target.mkdir(parents=True)
    now = files_below(folder)
    for name in now:
        if name in installed:
            continue
        source = folder / name
        info = source.lstat()
        reason = None
        if not stat.S_ISREG(info.st_mode):
            reason = "link"
        elif info.st_size > MAX_BYTES:
            reason = "size"
        elif copied >= MAX_FILES:
            reason = "number"
        if reason:
            left_out.append({"path": name, "reason": reason})
            continue
        out = target / name
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, out, follow_symlinks=False)
        copied += 1
    after = snapshot(folder, installed)
    return left_out, [n for n in start if n not in set(now)], \
        [n for n in installed if after[n] != installed[n]]


class Stopped(Exception):
    """The caller stopped the script before the agent program was started."""


class Runner:
    def __init__(self, args, out, plan, tasks, program):
        self.out, self.plan, self.tasks, self.program = out, plan, tasks, program
        self.commit, self.skills = tool.git(ROOT, "rev-parse", "HEAD"), bundle_skills()
        self.lock, self.running, self.stopped = threading.Lock(), set(), False
        self.parallel = args.parallel

    def all(self, keys):
        """Run them; the number of runs without a record."""
        with concurrent.futures.ThreadPoolExecutor(self.parallel) as pool:
            jobs = [pool.submit(self.one, key) for key in keys]
            try:
                return sum(not job.result() for job in jobs)
            except BaseException:
                self.stopped = True
                for job in jobs:
                    job.cancel()
                with self.lock:
                    for process in self.running:
                        kill(process)
                raise  # the pool first waits until each stopped run is noted with its cost

    def one(self, key):
        if self.stopped:
            return False
        name, run, arm = key
        folder = Path(tempfile.mkdtemp(prefix="project-"))
        try:
            ended, cause, cost = self.attempt(key, folder)
        except Stopped:
            return False
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        with self.lock:
            if cause:
                with (self.out / "failed.jsonl").open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"task": name, "run": run, "arm": arm, "cause": cause,
                                        "cost_usd": cost}) + "\n")
                complain(f"{name}, run {run}, {arm}: {cause}; fix: repair the cause and start "
                         "the same command again")
            else:
                print(f"{name}, run {run}, {arm}: {ended}, {money([cost])}", flush=True)
        return not cause

    def attempt(self, key, folder):
        """(ending, cause of a failure, cost) of one run; saves its record."""
        name, run, arm = key
        task, installed = self.tasks[name], {}
        shutil.copytree(task.start, folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(*CLUTTER))
        start = files_below(folder)
        if arm == "with":
            installed = snapshot(folder, install(folder, task.data["profiles"],
                                                 task.data["languages"]))
        began = time.monotonic()
        raw, status, timed_out = self.start(task, folder)
        seconds = round(time.monotonic() - began, 1)
        log = Log(raw, folder, self.skills)
        ended, cause = log.verdict(arm, status, timed_out)
        values = log.values()
        if cause:
            return None, cause, values["cost_usd"]
        place = record_folder(self.out, key)
        try:
            if place.exists():  # it has no record, or the run would not be missing
                shutil.rmtree(place)
            left_out, deleted, changed = save_files(folder, place / "files", start, installed)
            write_json(place / "record.json", {
                "schema": 1, "task": name, "run": run, "arm": arm, "commit": self.commit,
                "task_digest": self.plan["tasks"][name],
                "standards_digest": self.plan["standards_digest"], "model": self.plan["model"],
                **values, "ended": ended, "seconds": seconds, "left_out": left_out,
                "deleted": deleted, "changed": changed})
        except OSError as err:  # for example a full disk; the cost must not be lost
            complain(f"{place}: the result cannot be saved ({err.strerror}); fix: repair it")
            return None, f"exit {status}", values["cost_usd"]
        return ended, None, values["cost_usd"]

    def start(self, task, folder):
        """(log, exit status, whether the time limit was reached)."""
        command = agent_call(self.program, task.data["prompt"], self.plan["model"],
                             self.plan["budget_usd"])
        with tempfile.TemporaryFile() as log:
            with self.lock:
                if self.stopped:
                    raise Stopped
                process = subprocess.Popen(command, cwd=folder, stdin=subprocess.DEVNULL,
                                           stdout=log, stderr=subprocess.DEVNULL,
                                           start_new_session=True)
                self.running.add(process)
            timed_out = False
            try:
                process.wait(timeout=RUN_SECONDS)
            except subprocess.TimeoutExpired:
                timed_out = True
            kill(process)
            process.wait()
            with self.lock:
                self.running.discard(process)
            log.seek(0)
            raw = log.read()
        if process.returncode < 0:
            raw = raw[:raw.rfind(b"\n") + 1]  # the last line may be cut off
        return raw, process.returncode, timed_out


def kill(process):
    """End the program and what it started; they share a process group."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def state_problems(out, dry_run):
    problems = []
    if tool.git(ROOT, "status", "--porcelain"):
        problems.append("the work tree has changes; fix: commit or discard them")
    if is_inside(out, ROOT):
        problems.append(f"{out} is inside the repository; fix: name a folder outside of it")
    if out.exists() and not out.is_dir():
        problems.append(f"{out} is no folder; fix: name a folder")
    temporary = tempfile.gettempdir()
    for place, name in ((ROOT, "the repository"), (out, str(out))):
        if is_inside(temporary, place):
            problems.append(f"{temporary} is inside {name}; fix: set TMPDIR to another folder")
    if not dry_run and not shutil.which("claude"):
        problems.append("the program claude was not found; fix: install it and sign in")
    return problems


def reserve(out):
    """Hold the folder until this process ends, so that no second one repeats its runs."""
    handle = os.open(out, os.O_RDONLY)
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise Failure(f"{out} is in use by another run; fix: wait for its end") from None


def mixed(folder, what):
    return Failure(f"{folder} holds results of another {what}; fix: use a new folder")


def extend_plan(out, args, tasks):
    """(the plan with the runs that were asked for, the present one or None)."""
    old = load_plan(out)
    new = {"schema": 1, "commit": tool.git(ROOT, "rev-parse", "HEAD"),
           "standards_digest": standards_digest(), "model": args.model,
           "budget_usd": args.budget, "runs": {}, "tasks": {}}
    if old:
        for key, what in (("standards_digest", "version of the standards"), ("model", "model"),
                          ("budget_usd", "limit")):
            if old[key] != new[key]:
                raise mixed(out, what)
        for name, digest in old["tasks"].items():
            if name not in tasks or tasks[name].digest() != digest:
                raise mixed(out, f"version of {name}")
        new |= {"commit": old["commit"], "runs": dict(old["runs"]), "tasks": dict(old["tasks"])}
    for name in args.task or sorted(tasks):
        new["tasks"][name] = tasks[name].digest()
        new["runs"][name] = max(new["runs"].get(name, 0), args.runs)
    return new, old


def cmd_run(args):
    out = Path(args.out).resolve()
    problems = state_problems(out, args.dry_run)
    if problems:
        raise Failure(*problems)
    problems = suite_problems()
    if problems:
        raise Failure(*problems)
    tasks = {name: Task(name) for name in all_tasks()}
    for task in tasks.values():
        task.load()
    if not args.dry_run:
        out.mkdir(parents=True, exist_ok=True)
        reserve(out)
    plan, old = extend_plan(out, args, tasks)
    names = args.task or sorted(tasks)
    asked = [k for k in planned(plan, tasks) if k[0] in names and k[1] <= args.runs]
    missing = [k for k in asked if not load_record(out, k)]
    rules = sum(tasks[n].with_rules for n in names)
    print(f"tasks: {len(names)} ({rules} with rules, {len(names) - rules} without)")
    print(f"runs: {len(missing)} missing of {len(asked)} ({args.runs} for each task, with and "
          "without the standards)")
    print(f"model: {plan['model']}")
    print(f"limit: {args.budget:.2f} USD for each run, {len(missing) * args.budget:.2f} USD in "
          f"the worst case; spent so far: {money(spent(out, old, tasks))}", flush=True)
    if args.dry_run:
        print("nothing was started")
        return 0
    write_json(out / "plan.json", plan)
    failed = Runner(args, out, plan, tasks, shutil.which("claude")).all(missing)
    print(f"runs: {len(asked) - failed} of {len(asked)} have a record; spent so far: "
          f"{money(spent(out, plan, tasks))}")
    return 1 if failed else 0


# ---------- Report ----------

def cell(text):
    return plain(text).replace("|", "\\|")


def cmd_report(args):
    folder = Path(args.folder)
    plan = load_plan(folder)
    if not plan:
        raise Failure(f"{folder}: no plan.json; fix: name the folder of --out")
    tasks, problems = {}, []
    for name, digest in sorted(plan["tasks"].items()):
        tasks[name] = Task(name)
        if tasks[name].load():
            problems.append(f"{folder}: task {name} does not exist; fix: use a commit that has it")
        elif tasks[name].digest() != digest:
            problems += mixed(folder, f"version of {name}").messages
    if problems:
        raise Failure(*problems)
    records = {}
    for key in planned(plan, tasks):
        try:
            records[key] = load_record(folder, key)
        except Failure as failure:
            problems += failure.messages
    if problems:
        raise Failure(*problems)
    failures = load_failures(folder)
    grades = grade_records(folder, tasks, records)
    print("\n".join(report_lines(args.folder, plan, tasks, records, failures, grades)))
    return 0


def grade_records(folder, tasks, records):
    """{run: {criterion: bool}} of the runs that ended with success."""
    keys = [k for k, r in records.items()
            if r and r["ended"] == "success" and tasks[k[0]].with_rules]
    with concurrent.futures.ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        found = list(pool.map(
            lambda k: grade(tasks[k[0]], record_folder(folder, k) / "files"), keys))
    bad = [f"tasks/{k[0]}: grade.py: {problem}" for k, (_, problem) in zip(keys, found) if problem]
    if bad:
        raise Failure(*dict.fromkeys(bad))
    return {k: answer for k, (answer, _) in zip(keys, found)}


def report_lines(folder, plan, tasks, records, failures, grades):
    done = {k: r for k, r in records.items() if r}
    finished = {k: r for k, r in done.items() if r["ended"] == "success"}
    models = list(dict.fromkeys([plan["model"], *sorted(
        {r["model_used"] for r in done.values() if r["model_used"]})]))
    versions = sorted({r["claude"] for r in done.values() if r["claude"]})
    lines = ["# Test tasks", "", plain(
        f"standards {plan['commit'][:12]}, model {', '.join(models)}, claude "
        f"{', '.join(versions) or 'unknown'}"), "",
        "| Task | Criterion | Source | With the standards | Without |", "|---|---|---|---|---|"]
    kept, missed = {arm: [0, 0] for arm in ARMS}, []
    for name, task in tasks.items():
        for one in task.criteria:
            counts = []
            for arm in ARMS:
                answers = [(k, a[one["id"]]) for k, a in grades.items()
                           if k[0] == name and k[2] == arm]
                met = sum(a for _, a in answers)
                kept[arm][0] += met
                kept[arm][1] += len(answers)
                counts.append(f"{met} of {len(answers)}")
                if arm == "with":
                    missed += [(k, one["id"]) for k, a in answers if not a]
            lines.append(f"| {name} | {one['id']}: {cell(one['text'])} | "
                         f"{one.get('rule', 'task')} | {counts[0]} | {counts[1]} |")
    lines += ["", "| Task | Expected skill | Loaded | Standard opened |", "|---|---|---|---|"]
    for name, task in tasks.items():
        runs = [r for k, r in finished.items() if k[0] == name and k[2] == "with"]
        skill, own = task.data["skill"], set(task.data["standards"])
        loaded = sum(skill in r["skills_loaded"] if skill != "none" else
                     bool(r["skills_loaded"]) for r in runs)
        opened = sum(bool(own & set(r["standards_opened"]) if own else r["standards_opened"])
                     for r in runs)
        lines.append(f"| {name} | {skill} | {loaded} of {len(runs)} | {opened} of {len(runs)} |")
    stopped = {k: r for k, r in done.items() if k not in finished}
    absent = [k for k, r in records.items() if not r]
    cost = money([r["cost_usd"] for r in done.values()] + [f["cost_usd"] for f in failures])
    lines += ["", f"Kept: {kept['with'][0]} of {kept['with'][1]} with the standards, "
                  f"{kept['without'][0]} of {kept['without'][1]} without.",
              f"Cost: {cost}. Runs: {len(records)} planned, {len(finished)} graded or without "
              f"rules, {len(stopped)} stopped at a limit, {len(absent)} without a result.",
              "A few runs for each task show only large differences."]

    def block(title, items):
        if items:
            lines.extend(["", title, *(f"- {plain(item)}" for item in items)])

    def run_name(key):
        return f"{key[0]}, run {key[1]}, {key[2]}"
    block("Not graded, because the run was stopped or has no result:",
          [f"{run_name(k)}: {r['ended']}" for k, r in stopped.items()] +
          [f"{run_name(k)}: no result" for k in absent])
    block("Files that were left out of a result:",
          [f"{run_name(k)}: {x['path']} ({x['reason']})" for k, r in done.items()
           for x in r["left_out"]])
    block("Look at these results. If one is right, add it to the solutions of its task:",
          [f"{k[0]}, run {k[1]}: {one}: {record_folder(Path(folder), k) / 'files'}"
           for k, one in missed])
    return lines


# ---------- Arguments ----------

def in_range(kind, low, high, above=False):
    def convert(text):
        value = kind(text)
        if not (low < value if above else low <= value) or not value <= high:
            limits = f"above {low} and at most {high}" if above else f"from {low} to {high}"
            raise argparse.ArgumentTypeError(f"{text} is not {limits}")
        return value
    convert.__name__ = kind.__name__
    return convert


def known_task(text):
    if text not in all_tasks():
        raise argparse.ArgumentTypeError(f"{plain(text)} is no task; use one of "
                                         f"{', '.join(all_tasks())}")
    return text


def default_model():
    settings = tomllib.loads((ROOT / "standards.toml").read_text("utf-8"))
    return settings["agents"]["models"]["default"]


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("check", help="are the tasks fair?", allow_abbrev=False)
    one.add_argument("task", nargs="*", type=known_task, help="only these tasks; default all")
    one.set_defaults(call=cmd_check)
    one = commands.add_parser("run", help="let agents work on the tasks", allow_abbrev=False)
    one.add_argument("--out", required=True, metavar="<folder>",
                     help="where the results go, outside the repository")
    one.add_argument("--task", action="append", type=known_task, metavar="<id>",
                     help="only this task, may be repeated; default all")
    one.add_argument("--runs", type=in_range(int, 1, 20), default=3, metavar="<n>",
                     help="runs per task and arm, 1 to 20; default 3")
    one.add_argument("--model", default=default_model(), metavar="<id>",
                     help="default agents.models.default of standards.toml")
    one.add_argument("--budget", type=in_range(float, 0, 10, above=True), default=1.0,
                     metavar="<usd>", help="limit of one run, above 0 and at most 10; default 1")
    one.add_argument("--parallel", type=in_range(int, 1, 3), default=3, metavar="<n>",
                     help="runs at the same time, 1 to 3; default 3")
    one.add_argument("--dry-run", action="store_true", help="print the plan and start nothing")
    one.set_defaults(call=cmd_run)
    one = commands.add_parser("report", help="grade the saved results", allow_abbrev=False)
    one.add_argument("folder", metavar="<folder>")
    one.set_defaults(call=cmd_report)
    args = parser.parse_args(argv)
    if getattr(args, "task", None):
        args.task = list(dict.fromkeys(args.task))
    return args


def stop(*_):
    raise KeyboardInterrupt


def main(argv):
    args = parse(argv)
    for one in (signal.SIGTERM, signal.SIGHUP):  # as Ctrl-C: no agent may run on alone
        if signal.getsignal(one) != signal.SIG_IGN:  # nohup ignores one on purpose
            signal.signal(one, stop)
    try:
        return args.call(args)
    except Failure as failure:
        for message in failure.messages:
            complain(message)
        return 1
    except KeyboardInterrupt:
        complain("stopped; fix: start the same command again to go on")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
