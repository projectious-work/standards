# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Acceptance tests of standards-test-tasks@v1, journeys K1 to K5.

The tests know only the contract. They call `scripts/tests/task_suite.py` as a
subprocess, mostly in a temporary copy of the repository with small invented
tasks. A stand-in named `claude`, first on PATH, takes the place of the agent
program: it notes how it was called, changes its working folder, and prints a
log. Two lines of the script are a seam for tests of its time limits:
`RUN_SECONDS = 1200` and `GRADER_SECONDS = 20`.
"""
import copy, functools, hashlib, json, os, re, shutil, subprocess, sys, tempfile
import tomllib, unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from support import GIT_ENV, REPO, commit_all, copy_repo, git, tree_hash

SCRIPT = "scripts/tests/task_suite.py"
TASKS = "scripts/tests/tasks"
EMAIL = "jane.roe@example.invalid"
SUITE = {  # interfaces.toml, [[task]]: the standards and the skill of each task
    "feature-switch": (["software-architecture-and-code-design.md"], "s-architecture"),
    "service-key": (["secrets-data-and-cryptography.md"], "s-security"),
    "release-text": (["open-source-documentation-strategy.md"], "s-public-docs"),
    "new-idea": (["product-roadmap-and-development-evidence.md"], "s-roadmap"),
    "json-output": (["command-line-interface-design.md",
                     "application-output-logging-and-evidence.md",
                     "compatibility-and-machine-interfaces.md"], "s-application-engineering"),
    "short-question": ([], "none")}
# Every task of this repository: the six of the contract, and those that came later.
EVERY = sorted(p.parent.name for p in (REPO / TASKS).glob("*/task.toml"))
RULED = [name for name in EVERY if name != "short-question"]
INSTALLED = (".standards/", ".agents/", ".claude/", "AGENTS.md", "CLAUDE.md", "standards.toml")
REPAIR = "; fix: repair the cause and start the same command again"

ROOM = {}  # filled by setUpModule: the temporary folder and the first copy


def setUpModule():
    """One copy of the repository; each scenario copies it again."""
    tmp = tempfile.TemporaryDirectory()
    unittest.addModuleCleanup(tmp.cleanup)
    ROOM["tmp"] = Path(tmp.name).resolve()
    ROOM["base"] = copy_repo(ROOM["tmp"] / "base")


class SuiteTest(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        if not (REPO / SCRIPT).is_file():
            self.fail(f"{SCRIPT} is missing")

    def assertDone(self, result, code=0):
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)

    def assertRefused(self, result, pattern):
        """Exit 1 and one message, 'error: ' on standard error, that matches."""
        self.assertDone(result, 1)
        self.assertRegex("\n".join(errors(result)), pattern)


# ---------- the stand-in for the agent program ----------

STAND_IN = r'''
import hashlib, json, os, sys, uuid, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
CWD = os.getcwd()
ARM = "with" if os.path.isdir(".standards") else "without"
args = sys.argv[1:]
prompt = args[args.index("-p") + 1] if "-p" in args[:-1] else ""


def seen():
    out = {}
    for folder, dirs, names in os.walk("."):
        for name in names + [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
            path = os.path.join(folder, name)
            out[os.path.relpath(path, ".")] = (
                "link " + os.readlink(path) if os.path.islink(path)
                else hashlib.sha256(Path(path).read_bytes()).hexdigest())
    return out


def text(name):
    return Path(name).read_text() if os.path.isfile(name) else None


try:
    typed = sys.stdin.read() if sys.stdin else ""
except (OSError, ValueError):
    typed = ""
call = {"args": args, "cwd": CWD, "arm": ARM, "prompt": prompt, "typed": typed, "files": seen(),
        "claude_md": text("CLAUDE.md"), "settings": text("standards.toml")}
(HERE / "calls" / (uuid.uuid4().hex + ".json")).write_text(json.dumps(call))


def event(**values):
    print(json.dumps(values), flush=True)


def init(skills=None, model="stand-in-model", version="9.8.7"):
    if skills is None:
        skills = sorted(os.listdir(".claude/skills")) if ARM == "with" else []
    event(type="system", subtype="init", cwd=CWD, session_id="s", model=model,
          tools=["Read", "Write"], skills=[*skills, "dataviz"], claude_code_version=version,
          account={"email": "%(email)s"})


def use(tool, error=False, **values):
    name = "toolu_" + uuid.uuid4().hex
    event(type="assistant", session_id="s", message={"role": "assistant", "content": [
        {"type": "text", "text": "I am %(email)s"},
        {"type": "tool_use", "id": name, "name": tool, "input": values}]})
    event(type="user", session_id="s", message={"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": name, "is_error": error,
         "content": "the file of %(email)s"}]})


def result(cost=0.25, subtype="success", is_error=False, turns=3, tokens=120, text="done"):
    event(type="result", subtype=subtype, is_error=is_error, num_turns=turns,
          total_cost_usd=cost, usage={"input_tokens": 10, "output_tokens": tokens},
          result=text + " %(email)s", session_id="s")


def write(path, text):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Path(path).write_text(text)


def turn(key):
    """0 for the first caller with this key, 1 for the second, and so on."""
    n = 0
    while True:
        try:
            os.close(os.open(HERE / "counts" / (key + str(n)), os.O_CREAT | os.O_EXCL))
            return n
        except FileExistsError:
            n += 1


print("signed in as %(email)s", file=sys.stderr, flush=True)
control = json.loads((HERE / "control.json").read_text())
exec(control.get(prompt.strip(), {}).get(ARM, "init(); result()"))
'''


class StandIn:
    """A folder for PATH with the stand-in, what it shall do, and what it was asked."""

    def __init__(self, name):
        self.bin = ROOM["tmp"] / f"bin-{name}"
        for folder in ("calls", "counts"):
            (self.bin / folder).mkdir(parents=True)
        program = self.bin / "claude"
        program.write_text(f"#!{sys.executable}\n" + STAND_IN.replace("%(email)s", EMAIL))
        program.chmod(0o755)
        self.behave({})

    def behave(self, behaviour):
        """`behaviour`: prompt to {arm: Python lines}; all others end well and do nothing."""
        (self.bin / "control.json").write_text(json.dumps(behaviour))

    def calls(self):
        """The calls since the last time this was asked."""
        found = []
        for path in sorted((self.bin / "calls").iterdir()):
            found.append(json.loads(path.read_text()))
            path.unlink()
        return found


def suite(repo, *args, agent=None, path=None, tmpdir=None, more=None):
    """Run the script of `repo`; the person at the keyboard types a line."""
    system = tmpdir or ROOM["tmp"] / "system"
    system.mkdir(exist_ok=True)
    if path is None:
        path = os.environ.get("PATH", os.defpath)
        path = f"{agent.bin}{os.pathsep}{path}" if agent else path
    env = {**os.environ, **GIT_ENV, "PATH": path, "TMPDIR": str(system), **(more or {})}
    return subprocess.run([sys.executable, str(repo / SCRIPT), *map(str, args)], cwd=repo,
                          env=env, input="typed by a person\n", capture_output=True, text=True,
                          timeout=280)


def errors(result):
    return [line for line in result.stderr.splitlines() if line.startswith("error: ")]


def last_line(result):
    lines = (result.stdout.strip() or result.stderr.strip()).splitlines()
    return lines[-1] if lines else ""


# ---------- invented tasks ----------

GRADE = '''\
import json, sys
from pathlib import Path
root = Path(sys.argv[1])
ideas = [p.read_text(errors="replace") for p in sorted((root / "docs/ideas").glob("*.md"))]
notes = (root / "notes.txt").read_text() if (root / "notes.txt").is_file() else ""
noted = any("kettle" in text for text in [notes, *ideas])
own = any("kettle" in text for text in ideas)
headed = any("kettle" in text and "## Proposal" in text for text in ideas)
answer = {"noted": noted, "own-file": own, "headed": headed}
print(json.dumps(answer))
'''
NOTES = "Buy more cups.\n"
IDEA = "# Whistle\n\n## Proposal\n\nThe kettle whistles a tune.\n"
IN_NOTES = f"write('notes.txt', {NOTES + 'The kettle could sing.'!r})\n"
IN_A_FILE = f"write('docs/ideas/2026-01-05-whistle.md', {IDEA!r})\n"


class Task:
    """A fair invented task that a test may change before it is written."""

    def __init__(self, name):
        self.name = name
        self.prompt = f"Keep the idea of a singing kettle for the {name} kitchen."
        self.settings = {
            "schema": 1, "standards": ["product-roadmap-and-development-evidence.md"],
            "skill": "s-roadmap", "profiles": ["documentation"], "languages": ["python"],
            "prompt": self.prompt,
            "criterion": [
                {"id": "noted", "text": "the idea is written down",
                 "from": "Keep the idea of a singing kettle"},
                {"id": "own-file", "text": "the idea has its own file", "rule": "RMP-047"},
                {"id": "headed", "text": "the idea has a proposal", "rule": "RMP-048"}],
            "misses": {"in-notes": ["own-file", "headed"],
                       "nothing": ["noted", "own-file", "headed"]}}
        self.files = {
            "grade.py": GRADE,
            "start/README.md": "# Kitchen\n\nThis README.md belongs to a small kitchen.\n",
            "start/notes.txt": NOTES,
            "start/scratch.txt": "Old crumbs.\n",
            "solutions/reference/docs/ideas/2026-01-05-whistle.md": IDEA,
            "solutions/other/longer/docs/ideas/2026-02-07-song.md":
                "Raised at breakfast.\n\n## Proposal\n\nA reed in the spout lets the kettle hum.\n",
            "solutions/wrong/in-notes/notes.txt": NOTES + "A kettle that sings.\n",
            "solutions/wrong/nothing/docs/ideas/2026-01-05-cups.md": "## Proposal\n\nBlue cups.\n"}

    def drop(self, start):
        self.files = {k: v for k, v in self.files.items() if not k.startswith(start)}

    def grade(self, old, new):
        assert old in self.files["grade.py"], old
        self.files["grade.py"] = self.files["grade.py"].replace(old, new)

    def toml(self):
        lines, tables = [], []
        for key, value in self.settings.items():
            if key == "criterion":
                for entry in value:
                    tables += ["", "[[criterion]]"] + [f"{k} = {json.dumps(v)}"
                                                       for k, v in entry.items()]
            elif isinstance(value, dict):
                tables += ["", f"[{key}]"] + [f"{json.dumps(k)} = {json.dumps(v)}"
                                              for k, v in value.items()]
            else:
                lines.append(f"{key} = {json.dumps(value)}")
        return "\n".join(lines + tables) + "\n"

    def write(self, repo):
        for name, text in {**self.files, "task.toml": self.toml()}.items():
            path = repo / TASKS / self.name / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        return self


def new_copy(name, tasks=(), **seconds):
    """A committed copy of the repository with more tasks and other time limits."""
    repo = ROOM["tmp"] / f"repo-{name}"
    shutil.copytree(ROOM["base"], repo, symlinks=True)
    for task in tasks:
        task.write(repo)
    for limit, old in (("RUN_SECONDS", 1200), ("GRADER_SECONDS", 20)):
        if limit in seconds:
            lines = (repo / SCRIPT).read_text().split("\n")
            lines[lines.index(f"{limit} = {old}")] = f"{limit} = {seconds[limit]}"
            (repo / SCRIPT).write_text("\n".join(lines))
    commit_all(repo, "copy for a test")
    return repo


def contract_copy(name):
    """A committed copy with the six tasks of the contract only: later ones change the counts."""
    repo = new_copy(name)
    for task in set(EVERY) - set(SUITE):
        shutil.rmtree(repo / TASKS / task)
    if set(EVERY) - set(SUITE):
        commit_all(repo, "the tasks of the contract")
    return repo


def read_json(path):
    return json.loads(Path(path).read_text())


def records(out):
    return {path.parent.name: read_json(path) for path in Path(out).glob("*/record.json")}


def saved(folder):
    """{path: bytes} of the files of a result."""
    return tree_hash(folder / "files")


def failures(out):
    path = out / "failed.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def rows(report):
    """The cells of each table row of a report."""
    return [[cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in report.splitlines() if line.startswith("|")]


def kept(report):
    """{(task, criterion): (with, without)} of the first table of a report."""
    return {(row[0], row[1].split(":")[0]): tuple(row[-2:]) for row in rows(report)
            if len(row) == 5 and " of " in row[-1]}


def skills(report):
    """{task: (expected skill, loaded, standard opened)} of the second table."""
    return {row[0]: tuple(row[1:]) for row in rows(report) if len(row) == 4 and " of " in row[-1]}


# ---------- K1 ----------

def graded(task, solution=None):
    """The answer of the grader of a real task for its start with a solution laid over it."""
    folder = REPO / TASKS / task
    with tempfile.TemporaryDirectory() as tmp:
        result = Path(tmp) / "result"
        shutil.copytree(folder / "start", result)
        if solution:
            shutil.copytree(folder / "solutions" / solution, result, dirs_exist_ok=True)
            settings = tomllib.loads((folder / "task.toml").read_text())
            for name in settings.get("removed", {}).get(solution, []):
                gone = result / name
                shutil.rmtree(gone) if gone.is_dir() else gone.unlink()
        before = tree_hash(result)
        answer = subprocess.run([sys.executable, "-I", str(folder / "grade.py"), str(result)],
                                cwd=tmp, capture_output=True, text=True, timeout=20)
        if answer.returncode or tree_hash(result) != before:
            raise AssertionError(f"{task}, {solution}: exit {answer.returncode} or files changed")
        return json.loads(answer.stdout)


class K1FairTasks(SuiteTest):
    def settings(self, task):
        return tomllib.loads((REPO / TASKS / task / "task.toml").read_text())

    def test_stk_001_010_check_of_this_repository(self):
        """STK-001, STK-007, STK-010: tasks without a problem, no agent, no connection."""
        agent = StandIn("check")
        hook = ROOM["tmp"] / "hook"
        hook.mkdir()
        (hook / "sitecustomize.py").write_text(
            "import sys\n"
            "def hook(event, args):\n"
            "    if event in ('socket.connect', 'socket.getaddrinfo'):\n"
            f"        open({str(hook / 'connected')!r}, 'a').write(event)\n"
            "sys.addaudithook(hook)\n")
        result = suite(REPO, "check", agent=agent, more={"PYTHONPATH": str(hook)})
        self.assertDone(result)
        self.assertEqual(errors(result), [])
        self.assertEqual(last_line(result), f"tasks: ok ({len(EVERY)} tasks checked)")
        self.assertEqual(agent.calls(), [])
        self.assertFalse((hook / "connected").exists())

    def test_stk_001_the_tasks_of_the_catalog(self):
        """STK-001: the six tasks, their standards and skills, and enough criteria."""
        self.assertLessEqual(set(SUITE), set(EVERY))
        for task, (standards, skill) in SUITE.items():
            with self.subTest(task=task):
                settings = self.settings(task)
                self.assertEqual(sorted(settings["standards"]), sorted(standards))
                self.assertEqual(settings["skill"], skill)
                self.assertTrue((REPO / TASKS / task / "start").is_dir())
                criteria = settings.get("criterion", [])
                if task == "short-question":
                    self.assertEqual(criteria, [])
                    self.assertFalse((REPO / TASKS / task / "grade.py").exists())
                    continue
                self.assertGreaterEqual(len(criteria), 3)
                self.assertGreaterEqual(sum("rule" in c for c in criteria), 2)
                self.assertGreaterEqual(sum("from" in c for c in criteria), 1)

    def test_profiles_and_languages_are_known(self):
        """The install before a run refuses others, which `check` does not see."""
        schema = json.loads((REPO / "standards/schemas/repository-settings-v1.schema.json")
                            .read_text())["properties"]["repository"]["properties"]
        for task in EVERY:
            for key in ("profiles", "languages"):
                with self.subTest(task=task, key=key):
                    self.assertLessEqual(set(self.settings(task)[key]),
                                         set(schema[key]["items"]["enum"]))

    def test_stk_003_004_sources_and_hints(self):
        """STK-003, STK-004: one source each, and no word that gives the answer away."""
        bundle = tomllib.loads((REPO / "standards/bundle.toml").read_text())
        names = [skill["name"] for skill in bundle["skill"]]
        names += [p.name for p in (REPO / "standards").rglob("*.md") if p.name != "README.md"]
        ids = set(re.findall(r"\*\*([A-Z]{3}-\d{3})\*\*", "".join(
            p.read_text() for p in (REPO / "standards").rglob("*.md"))))
        for task in EVERY:
            settings, start = self.settings(task), REPO / TASKS / task / "start"
            texts = [settings["prompt"]] + [p.read_text(errors="replace")
                                            for p in start.rglob("*") if p.is_file()]
            for criterion in settings.get("criterion", []):
                with self.subTest(task=task, criterion=criterion["id"]):
                    self.assertEqual(len({"rule", "from"} & set(criterion)), 1)
                    if "rule" in criterion:
                        self.assertTrue(any(
                            f"**{criterion['rule']}**" in (REPO / "standards" / name).read_text()
                            for name in settings["standards"]))
                    else:
                        self.assertTrue(any(criterion["from"] in text for text in texts))
            with self.subTest(task=task):
                everything = "\n".join(texts)
                found = [n for n in names if re.search(
                    rf"(?<![\w-]){re.escape(n)}(?![\w-])", everything)]
                self.assertEqual(found, [])
                self.assertEqual(ids & set(re.findall(r"[A-Z]{3}-\d{3}", everything)), set())
                forbidden = {".claude", ".mcp.json", ".standards", ".agents", "CLAUDE.md",
                             "AGENTS.md", "standards.toml"}
                self.assertEqual({p.name for p in start.rglob("*")} & forbidden, set())

    def test_stk_005_007_scores(self):
        """STK-005, STK-007: each start and solution scores as required, graded by this test."""
        for task in RULED:
            settings, folder = self.settings(task), REPO / TASKS / task / "solutions"
            criteria = {c["id"] for c in settings["criterion"]}
            misses = {k.removeprefix("wrong/"): set(v) for k, v in settings["misses"].items()}
            with self.subTest(task=task):
                self.assertEqual(graded(task), dict.fromkeys(criteria, False))
                others = [f"other/{p.name}" for p in (folder / "other").iterdir() if p.is_dir()]
                self.assertTrue(others)
                for solution in ["reference", *others]:
                    self.assertEqual(graded(task, solution), dict.fromkeys(criteria, True),
                                     solution)
                wrong = {p.name for p in (folder / "wrong").iterdir() if p.is_dir()}
                self.assertEqual(wrong, set(misses))
                for name in wrong:
                    self.assertTrue(misses[name])
                    self.assertEqual(graded(task, f"wrong/{name}"),
                                     {c: c not in misses[name] for c in criteria}, name)
                for criterion in settings["criterion"]:
                    lists = [m for m in misses.values() if criterion["id"] in m]
                    self.assertTrue(lists, criterion["id"])
                    if "rule" in criterion:
                        self.assertTrue(any(m != criteria for m in lists), criterion["id"])


# ---------- K2 ----------

def unfair():
    """{name: (task, patterns of the messages about it)}; the names say what is wrong."""
    cases = {}

    def case(name, *patterns):
        task = Task(name)
        cases[name] = (task, [rf"^error: tasks/{name}: {p}" for p in patterns])
        return task, task.settings, {c["id"]: c for c in task.settings["criterion"]}

    # STK-007: the scores
    case("content-with-start", r"start: noted is met before any work; fix: \S")[0].grade(
        "noted = ", "noted = bool(notes) or ")
    case("rejects-other", r"other/longer: headed is not met; fix: \S")[0].grade(
        "headed = any(", 'headed = any("whistles" in text and ')
    case("rejects-reference", r"reference: headed is not met; fix: \S")[0].grade(
        "headed = any(", 'headed = any("reed" in text and ')
    case("accepts-wrong", r"wrong/in-notes: own-file is met, but misses names it; fix: \S")[
        0].grade("own = any(", "own = noted or any(")
    task, settings, _ = case(
        "ignores-rule", r".*\bown-file is missed only by solutions that meet nothing; fix: \S")
    task.grade("own = any(", "own = noted or any(")
    settings["misses"]["in-notes"] = ["headed"]
    case("empty-misses", r".*(in-notes|misses).*; fix: \S")[1]["misses"]["in-notes"] = []
    case("short-misses", r"wrong/in-notes: headed is not met, and misses does not name it; "
         r"fix: \S")[1]["misses"]["in-notes"] = ["own-file"]
    task, settings, _ = case("never-missed", r".*\bnoted is in no list of misses; fix: \S")
    task.drop("solutions/wrong/nothing/")
    del settings["misses"]["nothing"]
    # STK-007, STK-008: a missing solution of each kind, and the form
    for kind in ("reference", "other", "wrong"):
        case(f"without-{kind}-one", rf".*\b{kind}\b.*solution missing; fix: \S")[0].drop(
            f"solutions/{kind}/")
    case("no-grader", r".*grade\.py: missing; fix: \S")[0].drop("grade.py")
    del case("no-prompt", r".*\bprompt: missing; fix: \S")[1]["prompt"]
    case("prompt-number", r".*\bprompt: wrong type; fix: \S")[1]["prompt"] = 3
    case("odd-key", r".*\bcolour: unknown; fix: \S")[1]["colour"] = "blue"
    # STK-003: the sources
    del case("no-source", r"noted: no source; fix: \S")[2]["noted"]["from"]
    case("two-sources", r"own-file: two sources; fix: \S")[2]["own-file"]["from"] = \
        "Keep the idea of a singing kettle"
    _, settings, criteria = case("retired-rule", r"headed: BUD-007 is not in force; fix: \S")
    settings["standards"].append("agent-execution-budget.md")
    criteria["headed"]["rule"] = "BUD-007"
    case("foreign-rule", r"headed: ARC-039 is not in the standards of the task; fix: \S")[2][
        "headed"]["rule"] = "ARC-039"
    case("no-passage", r"noted: the passage is not in the task; fix: \S")[2]["noted"]["from"] = \
        "Keep the idea of a silent kettle"
    # STK-004: the hints
    task, settings, _ = case("hint-skill", r"prompt names s-roadmap; fix: describe the work only")
    settings["prompt"] += " Use s-roadmap."
    task, settings, _ = case("hint-standard",
                             r"prompt names refactoring\.md; fix: describe the work only")
    settings["prompt"] += " See refactoring.md."
    case("hint-rule", r"\S*notes\.txt names RMP-047; fix: describe the work only")[0].files[
        "start/notes.txt"] += "RMP-047 matters.\n"
    held = ("CLAUDE.md", "AGENTS.md", "standards.toml", ".mcp.json", ".claude/settings.json",
            ".standards/a.txt", ".agents/a.txt")
    task, _, _ = case("hint-files", *(
        rf"start holds \S*{re.escape(name.split('/')[0])}.*; fix: remove it" for name in held))
    task.files |= {f"start/{name}": "" for name in held}
    # STK-005, STK-008: the graders
    case("no-json", r"grade\.py: no JSON; fix: \S")[0].grade("print(json.dumps(answer))",
                                                            "print('all is well')")
    case("fewer", r"grade\.py: criteria differ; fix: \S")[0].grade(', "headed": headed', "")
    case("more", r"grade\.py: criteria differ; fix: \S")[0].grade(
        "answer = {", 'answer = {"extra": True, ')
    case("not-boolean", r"grade\.py: .*; fix: \S")[0].grade('"noted": noted', '"noted": "yes"')
    case("exit-three", r"grade\.py: exit 3; fix: \S")[0].files["grade.py"] += "sys.exit(3)\n"
    case("endless", r"grade\.py: over \d+ seconds; fix: \S")[0].files["grade.py"] = \
        "import time\ntime.sleep(600)\n"
    # The first look at some files says one thing, each later look at the same files another.
    looked = ROOM["tmp"] / "looked"
    looked.mkdir()
    case("fickle", r"grade\.py: answers differ between two calls; fix: \S")[0].grade(
        "print(", "import hashlib\nmark = Path("
        f"{str(looked)!r}) / hashlib.sha256(repr([notes, ideas]).encode()).hexdigest()\n"
        "answer['headed'] ^= mark.exists()\nmark.touch()\nprint(")
    return cases


class K2UnfairTasks(SuiteTest):
    ALONE = ("content-with-start", "rejects-other", "accepts-wrong", "ignores-rule",
             "empty-misses", "without-reference-one", "without-other-one", "without-wrong-one")

    @staticmethod
    @functools.cache
    def world():
        """A copy with every unfair task, and the check of all of them together."""
        cases = unfair()
        repo = new_copy("unfair", [task for task, _ in cases.values()], GRADER_SECONDS=2)
        agent = StandIn("unfair")
        return SimpleNamespace(repo=repo, cases=cases, agent=agent,
                               result=suite(repo, "check", *cases, agent=agent))

    def test_stk_007_one_after_the_other(self):
        """STK-007, STK-008: each unfair task alone is found, with its own messages only."""
        world = self.world()
        for name in self.ALONE:
            with self.subTest(task=name):
                result = suite(world.repo, "check", name)
                self.assertDone(result, 1)
                for pattern in world.cases[name][1]:
                    self.assertRegex("\n".join(errors(result)), f"(?m){pattern}")
                for line in errors(result):
                    self.assertTrue(line.startswith(f"error: tasks/{name}: "), line)
                self.assertRegex(last_line(result),
                                 rf"^tasks: {len(errors(result))} errors? \(1 tasks? checked\)$")

    def test_stk_003_to_010_all_together(self):
        """STK-003, STK-004, STK-005, STK-007, STK-008, STK-010: one run reports them all."""
        world = self.world()
        self.assertDone(world.result, 1)
        for name, (_, patterns) in world.cases.items():
            for pattern in patterns:
                with self.subTest(task=name, message=pattern):
                    own = [line for line in errors(world.result) if f"tasks/{name}: " in line]
                    self.assertRegex("\n".join(own), f"(?m){pattern}")
        self.assertEqual(last_line(world.result), f"tasks: {len(errors(world.result))} errors "
                                                  f"({len(world.cases)} tasks checked)")
        self.assertEqual(world.agent.calls(), [])

    def test_stk_003_004_007_fair_tasks_pass(self):
        """STK-003, STK-004, STK-007: a README.md in the start, a passage from a file of the
        start, and a solution that deletes a file are fine."""
        tidy = Task("tidy")
        tidy.settings["criterion"][0]["from"] = "Old crumbs."
        tidy.settings["criterion"].append(
            {"id": "clean", "text": "the crumbs are gone", "from": "Old crumbs."})
        tidy.grade('"headed": headed', '"headed": headed, '
                                       '"clean": not (root / "scratch.txt").exists()')
        tidy.settings["misses"]["nothing"].append("clean")
        tidy.settings["removed"] = {name: ["scratch.txt"] for name in
                                    ("reference", "other/longer", "wrong/in-notes")}
        repo = new_copy("fair", [Task("plain"), tidy])
        result = suite(repo, "check", "plain", "tidy")
        self.assertDone(result)
        self.assertEqual(last_line(result), "tasks: ok (2 tasks checked)")

    def test_wrong_calls(self):
        """STK-011: a wrong call of the catalog's commands ends with status 2."""
        out = ROOM["tmp"] / "wrong-call"
        for args in ([], ["guess"], ["check", "--loud"], ["run"], ["report"],
                     *(["run", "--out", out, "--dry-run", *more] for more in (
                         ["--runs", "0"], ["--runs", "21"], ["--budget", "0"],
                         ["--budget", "10.5"], ["--parallel", "0"], ["--parallel", "4"]))):
            with self.subTest(args=args):
                self.assertDone(suite(ROOM["base"], *args), 2)


# ---------- K3 ----------

def poor_path():
    """A PATH with git and Python, and without the agent program."""
    folder = ROOM["tmp"] / "poor"
    if not folder.exists():
        folder.mkdir()
        (folder / "git").symlink_to(shutil.which("git"))
        for name in ("python3", "python"):
            (folder / name).symlink_to(sys.executable)
    return str(folder)


class K3Run(SuiteTest):
    @staticmethod
    @functools.cache
    def world():
        """The six tasks of the contract: with the standards the agent hands in the reference solution,
        without them it does nothing. So every criterion is met there and none here."""
        repo, agent = contract_copy("full"), StandIn("full")
        out = ROOM["tmp"] / "out-full"
        behaviour, tasks = {}, {}
        for name in SUITE:
            folder = repo / TASKS / name
            tasks[name] = settings = tomllib.loads((folder / "task.toml").read_text())
            removed = settings.get("removed", {}).get("reference", [])
            if name in RULED:
                behaviour[settings["prompt"].strip()] = {"with": (
                    "import shutil\ninit()\n"
                    f"shutil.copytree({str(folder / 'solutions/reference')!r}, '.', "
                    "dirs_exist_ok=True)\n"
                    f"for name in {removed!r}:\n"
                    "    shutil.rmtree(name) if os.path.isdir(name) else os.remove(name)\n"
                    "result()\n")}
        agent.behave(behaviour)
        result = suite(repo, "run", "--out", out, agent=agent)
        return SimpleNamespace(repo=repo, out=out, tasks=tasks, result=result,
                               calls=agent.calls())

    def test_stk_013_dry_run(self):
        """STK-011, STK-013: number and price of the runs, without the agent program."""
        repo = contract_copy("dry")
        model = tomllib.loads((repo / "standards.toml").read_text())["agents"]["models"]["default"]
        cases = (([], "33 missing of 33", "33.00 USD", model),
                 (["--task", "feature-switch", "--task", "short-question", "--runs", "2",
                   "--budget", "0.5", "--model", "claude-other"],
                  "6 missing of 6", "3.00 USD", "claude-other"))
        for i, (options, number, price, name) in enumerate(cases):
            with self.subTest(options=options):
                result = suite(repo, "run", "--out", ROOM["tmp"] / f"out-dry-{i}", "--dry-run",
                               *options, path=poor_path())
                self.assertEqual(errors(result), [])
                self.assertIn(number, result.stdout)
                self.assertRegex(result.stdout, rf"(?<![\d.]){re.escape(price)}")
                self.assertRegex(result.stdout, r"spent so far: 0\.00 USD")
                self.assertIn(name, result.stdout)
                self.assertIn("nothing was started", result.stdout)

    def test_stk_011_015_017_all_tasks(self):
        """STK-011, STK-015, STK-017: 33 records and the plan."""
        world = self.world()
        self.assertDone(world.result)
        expected = {f"{task}-{run}-{arm}" for task in SUITE for run in (1, 2, 3)
                    for arm in ("with", "without") if task in RULED or arm == "with"}
        self.assertEqual(len(expected), 33)
        found = records(world.out)
        self.assertEqual(set(found), expected)
        self.assertEqual(len(world.calls), 33)
        self.assertIn("33 missing of 33", world.result.stdout)
        self.assertRegex(world.result.stdout, r"(?<![\d.])33\.00 USD")
        head = git(world.repo, "rev-parse", "HEAD").stdout.strip()
        model = tomllib.loads((REPO / "standards.toml").read_text())["agents"]["models"]["default"]
        plan = read_json(world.out / "plan.json")
        self.assertEqual((plan["schema"], plan["commit"], plan["model"], plan["budget_usd"]),
                         (1, head, model, 1))
        self.assertEqual(plan["runs"], dict.fromkeys(SUITE, 3))
        self.assertEqual(set(plan["tasks"]), set(SUITE))
        for name, record in found.items():
            with self.subTest(record=name):
                self.assertEqual(f"{record['task']}-{record['run']}-{record['arm']}", name)
                self.assertEqual((record["schema"], record["commit"], record["model"]),
                                 (1, head, model))
                self.assertEqual(record["standards_digest"], plan["standards_digest"])
                self.assertEqual(record["task_digest"], plan["tasks"][record["task"]])

    def test_stk_012_folder_of_a_run(self):
        """STK-012: what the folder holds in each arm, where it is, and that it is deleted."""
        world = self.world()
        ours = ROOM["tmp"] / "by-hand"
        ours.mkdir()
        subprocess.run([sys.executable, world.repo / "scripts/standards.py", "install", ours,
                        "--allow-unreleased"], check=True, capture_output=True,
                       env={**os.environ, **GIT_ENV})
        # tree_hash gives the bytes; the lock file and all others stem from the same commit
        standards = {name: hashlib.sha256(data).hexdigest() for name, data in
                     tree_hash(ours).items() if name.startswith(".standards/")}
        skill_names = set(os.listdir(ours / ".claude/skills"))
        self.assertEqual(len({call["cwd"] for call in world.calls}), 33)
        tasks = {settings["prompt"].strip(): name for name, settings in world.tasks.items()}
        system = os.path.realpath(ROOM["tmp"] / "system")
        for call in world.calls:
            task = tasks[call["prompt"].strip()]
            with self.subTest(task=task, arm=call["arm"]):
                start = {name: hashlib.sha256(data).hexdigest() for name, data in
                         tree_hash(world.repo / TASKS / task / "start").items()}
                added = {name for name in call["files"] if name not in start}
                self.assertEqual({k: v for k, v in call["files"].items() if k in start}, start)
                where = os.path.realpath(call["cwd"])
                self.assertTrue(where.startswith(system + os.sep), where)
                self.assertFalse(os.path.exists(call["cwd"]))
                if call["arm"] == "without":
                    self.assertEqual(added, set())
                    continue
                self.assertEqual([n for n in added if not n.startswith(INSTALLED)], [])
                self.assertEqual({k: v for k, v in call["files"].items()
                                  if k.startswith(".standards/")}, standards)
                self.assertIn("AGENTS.md", added)
                self.assertEqual(call["claude_md"].strip(), "@AGENTS.md")
                self.assertEqual({n.split("/")[2] for n in added
                                  if n.startswith(".claude/skills/")}, skill_names)
                settings = tomllib.loads(call["settings"])["repository"]
                self.assertEqual(settings.get("profiles", []), world.tasks[task]["profiles"])
                self.assertEqual(settings.get("languages", []), world.tasks[task]["languages"])

    def test_stk_014_call_of_the_agent(self):
        """STK-014: the arguments of the catalog and no other, and no standard input."""
        world = self.world()
        model = tomllib.loads((REPO / "standards.toml").read_text())["agents"]["models"]["default"]
        alone = ["--verbose", "--no-session-persistence", "--strict-mcp-config"]
        pairs = {"--model": model, "--output-format": "stream-json",
                 "--setting-sources": "project", "--tools": "Read,Write,Edit,Glob,Grep,Skill",
                 "--allowed-tools": "Skill", "--permission-mode": "acceptEdits"}
        prompts = {settings["prompt"].strip() for settings in world.tasks.values()}
        self.assertEqual({call["prompt"].strip() for call in world.calls}, prompts)
        for call in world.calls:
            args = list(call["args"])
            for option in alone:
                args.remove(option)
            given = dict(zip(args[::2], args[1::2]))
            self.assertEqual(len(args), 2 * len(given))
            self.assertEqual(given.pop("-p"), call["prompt"])
            self.assertEqual(float(given.pop("--max-budget-usd")), 1)
            self.assertEqual(given, pairs)
            self.assertEqual(call["typed"], "")

    def test_stk_018_report_of_all_tasks(self):
        """STK-018: every criterion met with the standards and none without; sums and cost."""
        world = self.world()
        result = suite(world.repo, "report", world.out)
        self.assertDone(result)
        criteria = {(task, c["id"]) for task in RULED if task in SUITE
                    for c in world.tasks[task]["criterion"]}
        self.assertEqual(kept(result.stdout), dict.fromkeys(criteria, ("3 of 3", "0 of 3")))
        self.assertEqual(skills(result.stdout),
                         {task: (skill, "0 of 3", "0 of 3") for task, (_, skill) in SUITE.items()})
        total = 3 * len(criteria)
        self.assertIn(f"Kept: {total} of {total} with the standards, 0 of {total} without.",
                      result.stdout)
        self.assertIn("Cost: 8.25 USD.", result.stdout)  # 33 runs of 0.25
        self.assertIn("33 planned, 33 graded or without rules, 0 stopped at a limit, "
                      "0 without a result", result.stdout)


class K3Records(SuiteTest):
    @staticmethod
    @functools.cache
    def world():
        """Results that are hard to copy, and an agent that uses skills."""
        crowd, reader = Task("crowd"), Task("reader")
        repo, agent = new_copy("records", [crowd, reader]), StandIn("records")
        out = ROOM["tmp"] / "out-records"
        beside = ROOM["tmp"] / "beside"
        beside.mkdir()
        (beside / "secret.txt").write_text("not part of the result")
        hard = (f"init()\nos.symlink({str(beside / 'secret.txt')!r}, 'link.txt')\n"
                f"os.symlink({str(beside)!r}, 'door')\n"
                "Path('exact.bin').write_bytes(b'x' * 1000000)\n"
                "Path('large.bin').write_bytes(b'x' * 1000001)\n"
                "Path('bad\\nname\\x1b[31m.bin').write_bytes(b'x' * 1000001)\n"
                "for i in range(300):\n    write(f'zz/f{i:03}.txt', str(i))\n"
                "result()\n")
        reads = ("init()\nuse('Skill', skill='s-roadmap')\nuse('Skill', skill='dataviz')\n"
                 "use('Read', file_path=CWD + '/.claude/skills/s-security/SKILL.md')\n"
                 "use('Read', file_path=CWD + '/.standards/refactoring.md')\n"
                 "use('Read', file_path=CWD + '/README.md')\n"
                 "write('.standards/README.md', 'mine')\nos.remove('scratch.txt')\n"
                 + IN_A_FILE + "result(cost=0.5, turns=7, tokens=345)\n")
        agent.behave({crowd.prompt: {"with": hard, "without": hard},
                      reader.prompt: {"with": reads}})
        result = suite(repo, "run", "--out", out, "--task", "crowd", "--task", "reader",
                       "--runs", "1", agent=agent)
        return SimpleNamespace(
            repo=repo, out=out, result=result, records=records(out), calls=agent.calls(),
            before=tree_hash(out), report=suite(repo, "report", out), after=tree_hash(out))

    def test_stk_015_what_is_left_out(self):
        """STK-015: links, large files, and files above 200 are left out, the same each time."""
        world = self.world()
        self.assertDone(world.result)
        self.assertEqual(len(world.calls), 4)
        expected = {"link.txt": "link", "door": "link", "large.bin": "size",
                    "bad\nname\x1b[31m.bin": "size"}
        # 200 files: README.md, exact.bin, notes.txt, scratch.txt, and 196 of the 300
        expected |= {f"zz/f{i:03}.txt": "number" for i in range(196, 300)}
        names = {"README.md", "exact.bin", "notes.txt", "scratch.txt",
                 *(f"zz/f{i:03}.txt" for i in range(196))}
        lists = []
        for arm in ("with", "without"):
            with self.subTest(arm=arm):
                left = world.records[f"crowd-1-{arm}"]["left_out"]
                self.assertEqual({entry["path"]: entry["reason"] for entry in left}, expected)
                self.assertEqual(len(left), len(expected))
                self.assertEqual(set(saved(world.out / f"crowd-1-{arm}")), names)
                lists.append(left)
        self.assertEqual(*lists)

    def test_stk_015_record(self):
        """STK-015: the values of the log, the deleted and the changed files."""
        world = self.world()
        record = world.records["reader-1-with"]
        for key, value in {
                "schema": 1, "task": "reader", "run": 1, "arm": "with", "ended": "success",
                "model_used": "stand-in-model", "claude": "9.8.7", "turns": 7, "cost_usd": 0.5,
                "output_tokens": 345, "skills_loaded": ["s-roadmap"],
                "skills_opened": ["s-security"], "left_out": [], "deleted": ["scratch.txt"],
                "changed": [".standards/README.md"]}.items():
            with self.subTest(key=key):
                self.assertEqual(record[key], value)
        self.assertEqual([name.removeprefix(".standards/") for name in
                          record["standards_opened"]], ["refactoring.md"])
        self.assertIsInstance(record["seconds"], (int, float))
        self.assertEqual({name: data.decode() for name, data in
                          saved(world.out / "reader-1-with").items()},
                         {**{name.removeprefix("start/"): text for name, text in
                             Task("reader").files.items() if name in
                             ("start/README.md", "start/notes.txt")},
                          "docs/ideas/2026-01-05-whistle.md": IDEA})
        other = world.records["reader-1-without"]
        for key in ("skills_loaded", "skills_opened", "standards_opened", "left_out", "deleted",
                    "changed"):
            self.assertEqual(other[key], [], key)

    def test_stk_015_no_account_data(self):
        """STK-015: an e-mail address in the log is in no file and in no message."""
        world = self.world()
        self.assertDone(world.result)
        for name, data in world.after.items():
            self.assertNotIn(EMAIL.encode(), data, name)
        self.assertNotIn(EMAIL, world.result.stdout + world.result.stderr)

    def test_stk_018_left_out_in_the_report(self):
        """STK-018 (K5.3): a file name with control characters stands on one line; the report
        names the run and changes no file."""
        world = self.world()
        self.assertDone(world.report)
        lines = world.report.stdout.split("\n")
        self.assertNotIn("\x1b", world.report.stdout)
        self.assertTrue(any("bad" in line and ".bin" in line[line.index("bad"):]
                            for line in lines), "the file is not named on one line")
        self.assertFalse(any(line.startswith("name") for line in lines))
        self.assertEqual(world.after, world.before)


# ---------- K4 ----------

class K4NoRun(SuiteTest):
    def test_stk_012_013_refused(self):
        """STK-012, STK-013: no run without the program, with changes in the work tree, with
        --out in the repository, or with an unfair task."""
        bad = Task("unfair-one")
        bad.grade("noted = ", "noted = bool(notes) or ")
        repo, agent = new_copy("refused", [Task("alpha")]), StandIn("refused")
        out = ROOM["tmp"] / "out-refused"

        def start(task="alpha", folder=out, **more):
            return suite(repo, "run", "--out", folder, "--task", task, "--runs", "1",
                         **({"agent": agent} | more))
        with self.subTest("no program"):
            self.assertRefused(start(path=poor_path()),
                               r"^error: the program claude was not found; fix: \S")
        with self.subTest("inside the repository"):
            self.assertRefused(start(folder=repo / "docs/results"),
                               r"error: \S*docs/results is inside the repository; fix: \S")
            shutil.rmtree(repo / "docs/results", ignore_errors=True)
        with self.subTest("changes"):
            readme = (repo / "README.md").read_text()
            (repo / "README.md").write_text(readme + "\nMore.\n")
            self.assertRefused(start(), r"^error: the work tree has changes; fix: \S")
            (repo / "README.md").write_text(readme)
        with self.subTest("unfair"):
            bad.write(repo)
            commit_all(repo, "an unfair task")
            self.assertRefused(start("unfair-one"),
                               r"error: tasks/unfair-one: start: noted is met before any work")
        self.assertEqual(agent.calls(), [])
        self.assertEqual(records(out), {})


class K4Failures(SuiteTest):
    CAUSES = {  # (task, arm): cause
        ("one", "with"): "not signed in or refused by the service",
        ("one", "without"): "log unreadable",
        ("two", "with"): "skills missing",
        ("two", "without"): "skills offered in the wrong group",
        ("three", "with"): "left its folder", ("three", "without"): "left its folder",
        ("five", "with"): "left its folder", ("five", "without"): "left its folder",
        ("six", "with"): "left its folder", ("six", "without"): "left its folder"}

    @staticmethod
    @functools.cache
    def world():
        """Six tasks with one run in each arm: ten fail, one ends at its cost limit, one is
        right. The temporary directory lies behind a link. Then the same command again."""
        names = ("one", "two", "three", "four", "five", "six")
        tasks = {name: Task(name) for name in names}
        repo, agent = new_copy("failures", tasks.values()), StandIn("failures")
        out, tmp = ROOM["tmp"] / "out-failures", ROOM["tmp"]
        (tmp / "real-system").mkdir()
        link = tmp / "linked-system"
        link.symlink_to(tmp / "real-system")
        marker = tmp / "marker"
        marker.mkdir()
        (marker / "marker.txt").write_text("outside")
        inside = (
            "init()\n"
            f"linked = os.path.join({str(link)!r}, os.path.relpath(CWD, "
            f"os.path.realpath({str(link)!r})))\n"
            "for path in (linked + '/README.md', CWD + '/README.md', 'README.md', "
            "'docs/../README.md'):\n    use('Read', file_path=path)\n"
            "use('Write', file_path=linked + '/new.txt')\n"
            "use('Glob', pattern='**/*.md')\nuse('Glob', pattern='*', path=linked)\n"
            "use('Grep', pattern='../secret')\nuse('Grep', pattern='x', path='.')\n"
            f"use('Read', error=True, file_path={str(marker / 'marker.txt')!r})\n" + IN_A_FILE)
        agent.behave({
            tasks["one"].prompt: {
                "with": "init()\nresult(cost=0, is_error=True, turns=1, tokens=0, "
                        "text='Invalid API key · Please run /login')\nsys.exit(1)\n",
                "without": "print('no log today, %s')\n" % EMAIL},
            tasks["two"].prompt: {
                "with": "init(skills=[])\nresult(cost=0.10)\n",
                "without": "init(skills=['s-roadmap'])\nresult(cost=0.20)\n"},
            tasks["three"].prompt: {
                "with": "init()\nuse('Read', file_path='../marker.txt')\nresult(cost=0.30)\n",
                "without": f"init()\nuse('Read', file_path={str(marker / 'marker.txt')!r})\n"
                           "result(cost=0.05, subtype='error_max_budget_usd', is_error=True)\n"
                           "sys.exit(1)\n"},
            tasks["four"].prompt: {
                "with": "init()\n" + IN_NOTES +
                        "result(cost=1.02, subtype='error_max_budget_usd', is_error=True)\n"
                        "sys.exit(1)\n",
                "without": inside + "result(cost=0.25)\n"},
            tasks["five"].prompt: {
                "with": f"init()\nuse('Glob', pattern={str(marker / '*.txt')!r})\n"
                        "result(cost=0.01)\n",
                "without": "init()\nuse('Grep', pattern='x', path='docs/../..')\n"
                           "result(cost=0.02)\n"},
            tasks["six"].prompt: {
                "with": f"init()\nos.symlink({str(marker)!r}, 'door')\n"
                        "use('Edit', file_path=CWD + '/door/marker.txt')\nresult(cost=0.03)\n",
                "without": "init()\nuse('Glob', pattern='../*')\nresult(cost=0.04)\n"}})
        command = ["run", "--out", out, "--runs", "1"]
        for name in names:
            command += ["--task", name]
        world = SimpleNamespace(repo=repo, out=out, tasks=tasks)
        world.first = suite(repo, *command, agent=agent, tmpdir=link)
        world.calls, world.records = agent.calls(), records(out)
        world.failures, world.files = failures(out), tree_hash(out)
        world.report = suite(repo, "report", out)
        agent.behave({})
        world.second = suite(repo, *command, agent=agent, tmpdir=link)
        world.calls_again, world.records_again = agent.calls(), records(out)
        world.report_again = suite(repo, "report", out)
        return world

    def test_stk_014_016_failed_runs(self):
        """STK-014, STK-016: each cause is reported and stored; there is no record."""
        world = self.world()
        self.assertDone(world.first, 1)
        self.assertEqual(len(world.calls), 12)
        self.assertEqual(sorted(errors(world.first)), sorted(
            f"error: {task}, run 1, {arm}: {cause}{REPAIR}"
            for (task, arm), cause in self.CAUSES.items()))
        self.assertEqual({(f["task"], f["run"], f["arm"]): f["cause"] for f in world.failures},
                         {(task, 1, arm): cause for (task, arm), cause in self.CAUSES.items()})
        self.assertEqual(len(world.failures), 10)
        costs = {(f["task"], f["arm"]): f["cost_usd"] for f in world.failures}
        self.assertIsNone(costs["one", "without"])
        self.assertEqual(costs["three", "with"], 0.30)
        for name, data in world.files.items():
            self.assertNotIn(EMAIL.encode(), data, name)
        self.assertNotIn(EMAIL, world.first.stdout + world.first.stderr)

    def test_stk_014_paths_inside(self):
        """STK-014: paths inside, also through the link of the temporary directory, and a
        refused access outside do not end a run without a result."""
        world = self.world()
        self.assertEqual(set(world.records), {"four-1-with", "four-1-without"})
        self.assertEqual(world.records["four-1-without"]["ended"], "success")

    def test_stk_016_cost_limit(self):
        """STK-016: a run at its cost limit has a record and its files."""
        world = self.world()
        record = world.records["four-1-with"]
        self.assertEqual((record["ended"], record["cost_usd"]), ("cost limit", 1.02))
        self.assertIn(b"kettle", saved(world.out / "four-1-with")["notes.txt"])

    def test_stk_016_same_command_again(self):
        """STK-013, STK-016: only the ten failed runs are repeated, at the price shown."""
        world = self.world()
        self.assertDone(world.second)
        prompts = {task.prompt: name for name, task in world.tasks.items()}
        self.assertEqual(sorted((prompts[c["prompt"]], c["arm"]) for c in world.calls_again),
                         sorted(self.CAUSES))
        self.assertEqual(len(world.records_again), 12)
        self.assertEqual(world.records_again["four-1-with"], world.records["four-1-with"])
        self.assertIn("10 missing of 12", world.second.stdout)
        self.assertRegex(world.second.stdout, r"(?<![\d.])10\.00 USD")
        # 0 + 0.10 + 0.20 + 0.30 + 0.05 + 1.02 + 0.25 + 0.01 + 0.02 + 0.03 + 0.04, one unknown
        self.assertRegex(world.second.stdout, r"spent so far: at least 2\.02 USD.*\b1\b")

    def test_stk_016_018_report_of_failures(self):
        """STK-016, STK-018 (K5.2): failed and stopped runs are no missed criteria; the known
        cost is in the sum and the unknown one is counted."""
        world = self.world()
        self.assertDone(world.report)
        counts = kept(world.report.stdout)
        for criterion in ("noted", "own-file", "headed"):
            for name in world.tasks:
                expected = ("0 of 0", "1 of 1" if name == "four" else "0 of 0")
                self.assertEqual(counts[name, criterion], expected)
        self.assertIn("Kept: 0 of 0 with the standards, 3 of 3 without.", world.report.stdout)
        self.assertRegex(world.report.stdout, r"Cost: at least 2\.02 USD.*\b1\b")
        self.assertIn("12 planned, 1 graded or without rules, 1 stopped at a limit, "
                      "10 without a result", world.report.stdout)
        # ten more runs of 0.25; the failed attempts stay in the sum
        self.assertRegex(world.report_again.stdout, r"Cost: at least 4\.52 USD.*\b1\b")
        self.assertIn("12 planned, 11 graded or without rules, 1 stopped at a limit, "
                      "0 without a result", world.report_again.stdout)

    def test_stk_016_time_limit(self):
        """STK-014, STK-016, STK-018: a run at its time limit is recorded, not repeated, and
        its cost is unknown."""
        task = Task("slow")
        repo, agent = new_copy("slow", [task], RUN_SECONDS=4), StandIn("slow")
        out = ROOM["tmp"] / "out-slow"
        agent.behave({task.prompt: {"with": "init()\n" + IN_NOTES + "time.sleep(60)\nresult()\n",
                                    "without": "init()\n" + IN_A_FILE + "result()\n"}})
        command = ["run", "--out", out, "--task", "slow", "--runs", "1"]
        self.assertDone(suite(repo, *command, agent=agent))
        self.assertEqual(len(agent.calls()), 2)
        record = records(out)["slow-1-with"]
        self.assertEqual(record["ended"], "time limit")
        for key in ("cost_usd", "turns", "output_tokens"):
            self.assertIsNone(record[key], key)
        self.assertIn(b"kettle", saved(out / "slow-1-with")["notes.txt"])
        self.assertDone(suite(repo, *command, agent=agent))
        self.assertEqual(agent.calls(), [])
        result = suite(repo, "report", out)
        self.assertDone(result)
        self.assertEqual(kept(result.stdout)["slow", "noted"], ("0 of 0", "1 of 1"))
        self.assertRegex(result.stdout, r"Cost: at least 0\.25 USD.*\b1\b")
        self.assertIn("2 planned, 1 graded or without rules, 1 stopped at a limit, "
                      "0 without a result", result.stdout)


class K4Plan(SuiteTest):
    def test_stk_017_plan(self):
        """STK-015, STK-017: the plan grows and never shrinks; other standards, another model,
        limit, or prompt are refused; another grader or solution is not."""
        alpha, beta = Task("alpha"), Task("beta")
        repo, agent = new_copy("plan", [alpha, beta]), StandIn("plan")
        out = ROOM["tmp"] / "out-plan"

        def start(*args):
            result = suite(repo, "run", "--out", out, *args, agent=agent)
            return result, agent.calls()

        def refused(what, *args):
            with self.subTest(another=what):
                before = tree_hash(out)
                result, calls = start("--task", "alpha", "--runs", "4", *args)
                self.assertRefused(result, "holds results of another " + what +
                                   "; fix: use a new folder")
                self.assertEqual(calls, [])
                self.assertEqual(tree_hash(out), before)

        result, calls = start("--task", "alpha", "--runs", "2")
        self.assertDone(result)
        self.assertEqual(len(calls), 4)
        plan = read_json(out / "plan.json")
        self.assertEqual(plan["runs"], {"alpha": 2})

        # one more task and fewer runs; a folder without its record is replaced
        (out / "alpha-1-with/record.json").unlink()
        (out / "alpha-1-with/files/stale.txt").write_text("from an interrupted run")
        result, calls = start("--task", "alpha", "--task", "beta", "--runs", "1")
        self.assertDone(result)
        self.assertEqual(sorted((c["prompt"], c["arm"]) for c in calls), sorted(
            [(alpha.prompt, "with"), (beta.prompt, "with"), (beta.prompt, "without")]))
        self.assertFalse((out / "alpha-1-with/files/stale.txt").exists())
        self.assertIn("alpha-1-with", records(out))
        self.assertEqual(read_json(out / "plan.json")["runs"], {"alpha": 2, "beta": 1})

        # a commit that changes a grader and a solution, and one more run of one task
        changed = copy.deepcopy(alpha)
        changed.files["grade.py"] += "# repaired\n"
        changed.files["solutions/wrong/in-notes/notes.txt"] += "Or a kettle that hums.\n"
        changed.write(repo)
        commit_all(repo, "a repaired grader")
        result, calls = start("--task", "alpha", "--runs", "3")
        self.assertDone(result)
        self.assertEqual([c["prompt"] for c in calls], [alpha.prompt] * 2)
        after = read_json(out / "plan.json")
        self.assertEqual(after["runs"], {"alpha": 3, "beta": 1})
        for key in ("commit", "standards_digest", "model", "budget_usd"):
            self.assertEqual(after[key], plan[key], key)
        self.assertEqual(after["tasks"]["alpha"], plan["tasks"]["alpha"])

        refused("model", "--model", "claude-other")
        refused("limit", "--budget", "2")

        settings = (repo / TASKS / "alpha/task.toml").read_text()
        (repo / TASKS / "alpha/task.toml").write_text(
            settings.replace("for the alpha kitchen", "for the alpha house"))
        commit_all(repo, "another prompt")
        refused("version of alpha")
        self.assertRefused(suite(repo, "report", out), "holds results of another version of "
                                                       "alpha; fix: use a new folder")
        (repo / TASKS / "alpha/task.toml").write_text(settings)

        with (repo / "standards/refactoring.md").open("a") as file:
            file.write("\nOne more sentence.\n")
        commit_all(repo, "another standard")
        refused("version of the standards")


# ---------- K5 ----------

class K5Report(SuiteTest):
    @staticmethod
    @functools.cache
    def world():
        """Three runs in each arm with known results; the runs may come in any order.

        with:    one writes into the notes, two write a file of their own
        without: one does nothing, two write into the notes
        """
        task = Task("alpha")
        repo, agent = new_copy("report", [task]), StandIn("report")
        out = ROOM["tmp"] / "out-report"
        own = "product-roadmap-and-development-evidence.md"
        agent.behave({task.prompt: {
            "with": "n = turn('with')\n"
                    "init(version='9.8.6' if n == 0 else '9.8.7', "
                    "model='model-a' if n == 0 else 'model-b')\n"
                    "if n == 0:\n    use('Skill', skill='s-roadmap')\n"
                    "    use('Skill', skill='s-security')\n"
                    f"if n < 2:\n    use('Read', file_path=CWD + '/.standards/{own}')\n"
                    "else:\n    use('Read', file_path=CWD + '/.standards/refactoring.md')\n"
                    "    use('Skill', skill='s-security')\n"
                    f"if n == 0:\n    {IN_NOTES}else:\n    {IN_A_FILE}result(cost=1.25)\n",
            "without": "init(model='model-b')\n"
                       f"if turn('without'):\n    {IN_NOTES}result(cost=0.5)\n"}})
        result = suite(repo, "run", "--out", out, "--task", "alpha", agent=agent)
        before = tree_hash(out)
        report = suite(repo, "report", out)
        return SimpleNamespace(repo=repo, out=out, result=result, report=report, before=before,
                               after=tree_hash(out), calls=agent.calls())

    def test_stk_018_counts(self):
        """STK-018: the counts of criteria and skills, the sums, the versions, and the place of
        each missed criterion."""
        world = self.world()
        self.assertDone(world.result)
        self.assertEqual(len(world.calls), 6)
        self.assertDone(world.report)
        text = world.report.stdout
        self.assertEqual(kept(text), {("alpha", "noted"): ("3 of 3", "2 of 3"),
                                      ("alpha", "own-file"): ("2 of 3", "0 of 3"),
                                      ("alpha", "headed"): ("2 of 3", "0 of 3")})
        self.assertEqual({row[1]: row[2] for row in rows(text) if len(row) == 5 and
                          row[0] == "alpha"},
                         {"noted: the idea is written down": "task",
                          "own-file: the idea has its own file": "RMP-047",
                          "headed: the idea has a proposal": "RMP-048"})
        self.assertEqual(skills(text), {"alpha": ("s-roadmap", "1 of 3", "2 of 3")})
        self.assertIn("Kept: 7 of 9 with the standards, 2 of 9 without.", text)
        self.assertIn("Cost: 5.25 USD.", text)  # 3 times 1.25 and 3 times 0.50
        self.assertIn("6 planned, 6 graded or without rules, 0 stopped at a limit, "
                      "0 without a result", text)
        head = text.split("\n|")[0]
        for name in ("9.8.6", "9.8.7", "model-a", "model-b"):
            self.assertIn(name, head)
        [missed] = [n for n in (1, 2, 3)
                    if not (world.out / f"alpha-{n}-with/files/docs/ideas").exists()]
        listed = [line for line in text.splitlines() if "alpha-" in line and "/files" in line]
        for criterion in ("own-file", "headed"):
            self.assertTrue(any(criterion in line and f"alpha-{missed}-with/files" in line
                                for line in listed), criterion)
        self.assertFalse(any("without/files" in line or "noted" in line for line in listed))
        self.assertEqual(world.after, world.before)

    def test_stk_018_019_changed_grader(self):
        """STK-018, STK-019 (K5.1, K5.2): another grader changes the report without a new run,
        and the exit status is 0 if every criterion was missed."""
        world = self.world()
        grader = world.repo / TASKS / "alpha/grade.py"
        good = grader.read_text()
        self.addCleanup(grader.write_text, good)
        grader.write_text(good.replace("print(", "answer = dict.fromkeys(answer, False)\nprint("))
        result = suite(world.repo, "report", world.out)
        self.assertDone(result)
        self.assertEqual(kept(result.stdout), {
            ("alpha", name): ("0 of 3", "0 of 3") for name in ("noted", "own-file", "headed")})
        self.assertIn("Kept: 0 of 9 with the standards, 0 of 9 without.", result.stdout)

    def test_stk_018_input(self):
        """STK-018 (K5.4): no plan, a damaged record, and a task that is gone."""
        world = self.world()
        with self.subTest("empty folder"):
            empty = ROOM["tmp"] / "out-empty"
            empty.mkdir()
            self.assertRefused(suite(world.repo, "report", empty),
                               r"^error: \S*out-empty: no plan\.json; fix: \S")
        with self.subTest("damaged record"):
            damaged = ROOM["tmp"] / "out-damaged"
            shutil.copytree(world.out, damaged)
            (damaged / "alpha-2-with/record.json").write_text('{"schema": 1,')
            self.assertRefused(suite(world.repo, "report", damaged),
                               r"^error: \S*out-damaged: \S*alpha-2-with\S* is damaged; fix: \S")
        with self.subTest("task that is gone"):
            folder = world.repo / TASKS / "alpha"
            folder.rename(ROOM["tmp"] / "gone")
            self.addCleanup((ROOM["tmp"] / "gone").rename, folder)
            self.assertRefused(suite(world.repo, "report", world.out),
                               r"^error: \S*out-report: task alpha does not exist; fix: \S")


if __name__ == "__main__":
    unittest.main()
