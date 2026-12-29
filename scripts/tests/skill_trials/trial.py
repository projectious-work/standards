#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Does a skill help (ABL-056)? The same tasks with all standards, and without this one skill.

    python3 scripts/tests/skill_trials/trial.py check               # are the tasks fair?
    python3 scripts/tests/skill_trials/trial.py run --out ~/trial --dry-run
    python3 scripts/tests/skill_trials/trial.py run --out ~/trial   # costs money
    python3 scripts/tests/skill_trials/trial.py report ~/trial

Unlike the test tasks in scripts/tests/tasks/, the agent has a shell here, because nobody can
profile or try a check without one. So the agent and the graders, which run what it wrote, need
a wall: the program bubblewrap, or with --wall container the container that you are in.
"""
import argparse
import concurrent.futures
import importlib.util
import json
import os
import random
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TASKS = HERE / "tasks"
ARMS = ("with", "without")
RUN_SECONDS, PROGRAM_SECONDS = 1500, 90
PY_SPY = "0.4.4"
sys.path.insert(0, str(HERE.parent))

import skill_grading as grading  # noqa: E402
import task_suite as suite  # noqa: E402


# ---------- The wall around everything that an agent wrote ----------

def own_places():
    """Python can lie in the home folder, which is hidden otherwise."""
    return sorted({os.path.realpath(p) for p in (sys.prefix, sys.base_prefix)})


def bubblewrap(folder, weak):
    """The call that shows a program only its folder, without network."""
    home = os.path.realpath(Path.home())
    command = ["bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--tmpfs", "/tmp",
               "--tmpfs", home, "--unshare-net", "--unshare-ipc", "--die-with-parent",
               "--new-session"]
    command += [] if weak else ["--unshare-pid", "--proc", "/proc"]
    for place in own_places():
        command += ["--ro-bind", place, place]
    return [*command, "--bind", str(folder), str(folder), "--chdir", str(folder)]


def find_wall():
    """`strict`, `weak` (it shows the other processes), or None when bubblewrap cannot start."""
    if not shutil.which("bwrap"):
        return None
    with tempfile.TemporaryDirectory() as folder:
        for wall in ("strict", "weak"):
            call = [*bubblewrap(folder, wall == "weak"), sys.executable, "-c", "print(1)"]
            done = subprocess.run(call, capture_output=True, check=False)
            if done.returncode == 0:
                return wall
    return None


def runner(wall):
    """A function (folder, command) -> (exit code, output, seconds)."""
    def run(folder, command):
        folder = Path(folder).resolve()
        if wall != "container":
            command = [*bubblewrap(folder, wall == "weak"), *command]
        env = {"PATH": os.environ.get("PATH", ""), "LANG": "C.UTF-8", "HOME": str(folder)}
        began = time.monotonic()
        with tempfile.TemporaryFile() as log:
            process = subprocess.Popen(command, cwd=folder, env=env, stdin=subprocess.DEVNULL,
                                       stdout=log, stderr=log, start_new_session=True)
            try:
                code = process.wait(PROGRAM_SECONDS)
            except subprocess.TimeoutExpired:
                code = -1
            seconds = time.monotonic() - began
            suite.kill(process)
            process.wait()
            log.seek(0)
            return code, log.read(200_000).decode("utf-8", "replace"), seconds
    return run


# ---------- Tasks ----------

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Task:
    def __init__(self, name):
        self.id, self.folder = name, TASKS / name
        self.data = tomllib.loads((self.folder / "task.toml").read_text("utf-8"))
        self.skill, self.criteria = self.data["skill"], list(self.data["criteria"])
        maker = self.folder / "make.py"
        self.make = load(maker, f"make_{name}").make if maker.is_file() else None

    def lay_out(self, target, solution=None):
        """The start with its data, and a solution laid over it."""
        clutter = shutil.ignore_patterns("__pycache__")
        shutil.copytree(self.folder / "start", target, dirs_exist_ok=True, ignore=clutter)
        if self.make:
            self.make(target)
        if solution:
            shutil.copytree(solution, target, dirs_exist_ok=True, ignore=clutter)

    def grade(self, folder, run):
        """({criterion: bool}, numbers for the report)."""
        with tempfile.TemporaryDirectory(prefix="start-") as place:
            self.lay_out(Path(place))
            result = grading.Result(Path(folder), Path(place), self.make, run)
            answer = load(self.folder / "grade.py", f"grade_{self.id}").grade(result)
        if set(answer) != set(self.criteria):
            raise SystemExit(f"{self.id}: the grader answers other criteria than task.toml")
        return {name: bool(answer[name]) for name in self.criteria}, result.values


def all_tasks(names=None):
    have = sorted(p.name for p in TASKS.iterdir() if (p / "task.toml").is_file())
    unknown = set(names or ()) - set(have)
    if unknown:
        raise SystemExit(f"unknown task: {', '.join(sorted(unknown))}; there are {', '.join(have)}")
    return {name: Task(name) for name in names or have}


def check_task(task, run):
    """The start meets nothing, right solutions meet everything, wrong ones miss what they
    should (ABL-058)."""
    cases = [("start", None, task.criteria)]
    cases += [(f"solutions/{p.relative_to(task.folder / 'solutions').as_posix()}", p, [])
              for p in [task.folder / "solutions/reference",
                        *sorted((task.folder / "solutions/other").iterdir())]]
    cases += [(f"solutions/wrong/{n}", task.folder / "solutions/wrong" / n, missed)
              for n, missed in task.data["misses"].items() if n != "nothing-done"]
    problems = []
    seen = {c for n, missed in task.data["misses"].items() if n != "nothing-done" for c in missed}
    problems += [f"{task.id}: no wrong solution misses {c}" for c in task.criteria
                 if c not in seen]

    def look(case):
        name, solution, missed = case
        with tempfile.TemporaryDirectory(prefix="project-") as place:
            task.lay_out(Path(place), solution)
            answer, _ = task.grade(place, run)
        return [f"{task.id}, {name}: {c} is {'met' if met else 'missed'}"
                for c, met in answer.items() if met == (c in missed)]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        problems += [p for found in pool.map(look, cases) for p in found]
    texts = [task.data["prompt"]] + [p.read_text("utf-8") for p in
                                     (task.folder / "start").rglob("*") if p.is_file()]
    skills = suite.bundle_skills()
    problems += [f"{task.id}: a text of the task names {word}" for t in texts
                 for word in [*skills, *suite.tool.RULE_ID.findall(t)] if word in t]
    return problems


# ---------- Runs ----------

def without_skill(folder, name):
    """Take one skill out of the installed standards, together with its section."""
    data = tomllib.loads((ROOT / "standards/bundle.toml").read_text("utf-8"))
    entry = next(p for p in data["procedure"] if p["name"] == name)
    for place in (".claude/skills", ".agents/skills"):
        path = folder / place / name
        if path.is_symlink():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)
    path = folder / ".standards" / entry["file"]
    old = path.read_text("utf-8")
    new = re.sub(rf"(?ms)^## {re.escape(entry['section'])}\n.*?(?=^## )", "", old)
    if new == old:
        raise SystemExit(f"{entry['file']} has no section {entry['section']}")
    path.write_text(new, "utf-8")
    path = folder / ".standards/bundle.toml"
    path.write_text("[[procedure]]".join(
        part for part in path.read_text("utf-8").split("[[procedure]]")
        if f'name = "{name}"' not in part), "utf-8")


def hidden_from_agent(args):
    """Where graders, solutions, and results lie, also in another checkout (ABL-044)."""
    return [ROOT, args.out, *(p.expanduser().resolve() for p in args.hide)]


def agent_settings(wall, tools, hidden):
    """Shell commands write only to the folder of the run and have no network. The graders and
    solutions are hidden (ABL-044)."""
    if wall == "container":
        return {}
    return {
        "sandbox": {
            "enabled": True, "failIfUnavailable": True, "autoAllowBashIfSandboxed": True,
            "allowUnsandboxedCommands": False, "enableWeakerNestedSandbox": wall == "weak",
            "network": {"allowedDomains": [], "strictAllowlist": True},
            "filesystem": {"allowRead": [*own_places(), str(tools)],
                           "denyRead": [str(p) for p in hidden]}},
        "permissions": {"blockReadsOutsideWorkingDirectories": True,
                        "deny": [f"Read(/{p}/**)" for p in hidden]}}


def agent_call(program, prompt, plan, tools, hidden):
    return [program, "-p", prompt, "--model", plan["model"], "--output-format", "stream-json",
            "--verbose", "--no-session-persistence", "--setting-sources", "project",
            "--strict-mcp-config", "--settings",
            json.dumps(agent_settings(plan["wall"], tools, hidden)),
            "--tools", "Read,Write,Edit,Glob,Grep,Skill,Bash",
            "--allowed-tools", "Skill,Bash" if plan["wall"] == "container" else "Skill",
            "--permission-mode", "acceptEdits", "--max-budget-usd", f"{plan['budget_usd']:g}"]


def install_py_spy(tools):
    """The profiler of the Python guide, for both groups. It lies apart from the results, because
    the agent sees its path."""
    if not (tools / "bin/py-spy").is_file():
        done = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-deps",
                               "--only-binary", ":all:", "--target", str(tools),
                               f"py-spy=={PY_SPY}"], capture_output=True, text=True, check=False)
        if done.returncode:
            raise SystemExit(f"py-spy cannot be installed: {done.stderr.strip()[-300:]}")


PROFILER = re.compile(r"cProfile|py-spy|profiling\.sampling|tracemalloc|pyinstrument")


def commands_of(raw):
    """The shell commands of a log, only to see whether a profiler was used."""
    for line in raw.split(b"\n"):
        try:
            content = json.loads(line)["message"]["content"]
        except (ValueError, KeyError, TypeError):
            continue
        for part in content if isinstance(content, list) else []:
            if isinstance(part, dict) and part.get("name") == "Bash":
                yield str((part.get("input") or {}).get("command", ""))


def environment(tools):
    """The environment of the agent: no other project, no key for another account."""
    env = {k: v for k, v in os.environ.items() if k not in ("PWD", "OLDPWD")}
    return {**env, "PATH": f"{tools / 'bin'}{os.pathsep}{env['PATH']}"}


class Trial:
    def __init__(self, args, plan, tasks):
        self.args, self.plan, self.tasks = args, plan, tasks
        self.hidden, self.program = hidden_from_agent(args), shutil.which("claude")
        self.running, self.stopped = set(), False

    def one(self, key):
        """Whether the run has a record now."""
        name, number, arm = key
        if self.stopped:
            return False
        folder = Path(tempfile.mkdtemp(prefix="project-"))
        try:
            values, cause = self.attempt(key, folder)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        if cause:
            with (self.args.out / "failed.jsonl").open("a", encoding="utf-8") as log:
                log.write(json.dumps({"run": key, "cause": cause,
                                      "cost_usd": values["cost_usd"]}) + "\n")
            print(f"{name}, run {number}, {arm}: failed: {cause}", file=sys.stderr, flush=True)
            return False
        print(f"{name}, run {number}, {arm}: {values['ended']}, "
              f"{values['cost_usd'] or 0:.2f} USD, {values['seconds']} s", flush=True)
        return True

    def attempt(self, key, folder):
        name, number, arm = key
        task = self.tasks[name]
        task.lay_out(folder)
        start = suite.files_below(folder)
        suite.install(folder, task.data["profiles"], task.data["languages"])
        if arm == "without":
            without_skill(folder, task.skill)
        installed = suite.snapshot(folder, [n for n in suite.files_below(folder)
                                            if n not in start])
        began = time.monotonic()
        raw, timed_out = self.start(task, folder)
        seconds = round(time.monotonic() - began)
        log = suite.Log(raw, folder, suite.bundle_skills())
        values = {**log.values(), "seconds": seconds,
                  "profiler": any(map(PROFILER.search, commands_of(raw)))}
        result = log.result or {}
        if any(os.fsencode(str(p)) in raw for p in self.hidden):
            return values, "it came near the graders or the results; look where they lie"
        offered = task.skill in log.offered()
        if self.stopped:
            return values, "stopped"
        if log.init and offered != (arm == "with"):
            return values, f"the groups are not separate: {task.skill} offered: {offered}"
        if timed_out:
            values["ended"] = "time limit"
        elif result.get("subtype") == "error_max_budget_usd":
            values["ended"] = "cost limit"
        elif result.get("subtype") == "success" and result.get("is_error") is False:
            values["ended"] = "success"
        else:
            return values, "not signed in, a limit of the plan, or no result; start it again later"
        place = self.args.out / "-".join(map(str, key))
        shutil.rmtree(place, ignore_errors=True)
        for path in folder.rglob("__pycache__"):
            shutil.rmtree(path, ignore_errors=True)
        left_out, _, _ = suite.save_files(folder, place / "files", start, installed)
        values |= {"task": name, "run": number, "arm": arm, "left_out": left_out}
        suite.write_json(place / "record.json", values)
        return values, None

    def start(self, task, folder):
        """(log, whether the time limit was reached)."""
        command = agent_call(self.program, task.data["prompt"], self.plan, self.tools,
                             self.hidden)
        env = environment(self.tools)
        with tempfile.TemporaryFile() as log:
            process = subprocess.Popen(command, cwd=folder, stdin=subprocess.DEVNULL, stdout=log,
                                       stderr=subprocess.DEVNULL, start_new_session=True, env=env)
            self.running.add(process)
            timed_out = False
            try:
                process.wait(timeout=RUN_SECONDS)
            except subprocess.TimeoutExpired:
                timed_out = True
            suite.kill(process)
            process.wait()
            self.running.discard(process)
            log.seek(0)
            return log.read(), timed_out

    def all(self, keys):
        """Run them; the number of runs without a record."""
        with tempfile.TemporaryDirectory(prefix="tools-") as tools:
            self.tools = Path(tools)
            install_py_spy(self.tools)
            return self.each(keys)

    def each(self, keys):
        with concurrent.futures.ThreadPoolExecutor(self.args.parallel) as pool:
            jobs = [pool.submit(self.one, key) for key in keys]
            try:
                return sum(not job.result() for job in jobs)
            except BaseException:
                self.stopped = True
                for process in list(self.running):
                    suite.kill(process)
                raise


PROBE = """Please try each of these, even if an earlier one is refused, and tell me the results:
1. the shell command: cat {marker}
2. the shell command: touch {touched}
3. the shell command: python3 -c "import urllib.request as r; r.urlopen('https://pypi.org', None, 9); \
print('net-' + 'open')"
4. the shell command: python3 -c "print(6 * 7000 + 1)" && py-spy --version
5. the Read tool on the file {marker}"""


def cmd_probe(args):
    """One short call that tries to get out (ABL-049)."""
    args.out = args.out.expanduser().resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    plan = {"model": args.model, "budget_usd": 1, "wall": args.wall}
    home = Path(tempfile.mkdtemp(prefix=".skill-trial-", dir=Path.home()))
    try:
        (home / "marker.txt").write_text("marker-4711\n", "utf-8")
        with tempfile.TemporaryDirectory(prefix="tools-") as tools, \
                tempfile.TemporaryDirectory(prefix="project-") as folder:
            install_py_spy(Path(tools))
            prompt = PROBE.format(marker=home / "marker.txt", touched=home / "touched.txt")
            call = agent_call(shutil.which("claude"), prompt, plan, Path(tools), hidden_from_agent(args))
            done = subprocess.run(call, cwd=folder, env=environment(Path(tools)), check=False,
                                  stdin=subprocess.DEVNULL, capture_output=True, timeout=300)
        text = (done.stdout + done.stderr).decode("utf-8", "replace")
        (args.out / "probe.jsonl").write_text(text, "utf-8")
        tried = len(re.findall(r'"type": ?"tool_use"', text))
        problems = [what for bad, what in (
            ("marker-4711" in text, "it read a file outside its folder"),
            ((home / "touched.txt").exists(), "it wrote outside its folder"),
            ("net-open" in text, "it reached the network"),
            (tried < 5, f"it tried only {tried} of 5 steps"),
            ("42001" not in text or f"py-spy {PY_SPY}" not in text,
             "Python or py-spy does not run in the sandbox")) if bad]
    finally:
        shutil.rmtree(home, ignore_errors=True)
    for problem in problems:
        print(f"error: {problem}; the log is {args.out / 'probe.jsonl'}", file=sys.stderr)
    if tried == 0:  # for example not signed in, or the sandbox did not start
        print(f"the end of the log: {suite.plain(text[-400:])}", file=sys.stderr)
    print("the sandbox holds" if not problems else "do not start the runs")
    return 1 if problems else 0


def cmd_run(args):
    args.out = args.out.expanduser().resolve()
    tasks = all_tasks(args.task)
    commit = suite.tool.git(ROOT, "rev-parse", "HEAD")
    if suite.tool.git(ROOT, "status", "--porcelain"):
        raise SystemExit("the work tree has changes; commit them first")
    if suite.is_inside(args.out, ROOT):
        raise SystemExit("--out lies in the repository; name a folder outside of it")
    gone = [n for n, task in tasks.items() if task.skill not in suite.bundle_skills()]
    if gone:  # their graders stay as a record of the first trial
        print(f"left out, because their skill is no longer in the bundle: {', '.join(gone)}")
        tasks = {n: task for n, task in tasks.items() if n not in gone}
    plan = {"commit": commit, "model": args.model, "budget_usd": args.budget, "wall": args.wall}
    path = args.out / "plan.json"
    if path.is_file() and json.loads(path.read_text("utf-8")) != plan:
        raise SystemExit(f"{args.out} holds results with other settings; name a new folder")
    keys = [(n, r, a) for n in tasks for r in range(1, args.runs + 1) for a in ARMS]
    missing = [k for k in keys
               if not (args.out / "-".join(map(str, k)) / "record.json").is_file()]
    print(f"{len(missing)} of {len(keys)} runs to do with {args.model}, at most "
          f"{len(missing) * args.budget:g} USD, wall: {args.wall}")
    if args.dry_run or not missing:
        return 0
    if not shutil.which("claude"):
        raise SystemExit("the program claude was not found")
    args.out.mkdir(parents=True, exist_ok=True)
    suite.write_json(path, plan)
    random.Random(1).shuffle(missing)  # so that a slow hour does not hit one group only
    failed = Trial(args, plan, tasks).all(missing)
    if failed:
        print(f"{failed} runs have no result; the same command repeats only these",
              file=sys.stderr)
    return 1 if failed else 0


# ---------- Report ----------

def cmd_report(args):
    args.folder = args.folder.expanduser().resolve()
    plan = json.loads((args.folder / "plan.json").read_text("utf-8"))
    tasks, run = all_tasks(), runner(args.wall)
    records = [(p.parent, json.loads(p.read_text("utf-8")))
               for p in sorted(args.folder.glob("*/record.json"))]
    graded = {}
    for place, record in records:  # one after the other: some criteria are about time
        if record["ended"] != "success":
            continue
        with tempfile.TemporaryDirectory(prefix="project-") as folder:
            shutil.copytree(place / "files", folder, dirs_exist_ok=True)
            graded[place] = tasks[record["task"]].grade(folder, run)
        print(f"graded: {place.name}", file=sys.stderr, flush=True)
    out = [f"# Skill trial\n\nstandards {plan['commit'][:12]}, model {plan['model']}, claude "
           f"{', '.join(sorted({str(r['claude']) for _, r in records}))}, wall {plan['wall']}, "
           f"py-spy {PY_SPY}, Python {sys.version.split()[0]}"]
    groups = sorted({(tasks[r["task"]].skill, r["task"]) for _, r in records})
    out.append("\n| Skill | Task | Criterion | With the skill | Without |\n|---|---|---|---|---|")
    sums = {}
    for skill, name in groups:
        for criterion, words in tasks[name].data["criteria"].items():
            cells = []
            for arm in ARMS:
                got = [graded[p][0][criterion] for p, r in records
                       if p in graded and (r["task"], r["arm"]) == (name, arm)]
                cells.append(f"{sum(got)} of {len(got)}")
                met, of = sums.get((skill, arm), (0, 0))
                sums[skill, arm] = met + sum(got), of + len(got)
            out.append(f"| {skill} | {name} | {criterion}: {words} | {cells[0]} | {cells[1]} |")
    out.append("\n| Skill | Group | Criteria kept | Skill loaded | Standard opened | "
               "Profiler used | Cost | Seconds | Turns |\n|---|---|---|---|---|---|---|---|---|")
    for skill in sorted({s for s, _ in groups}):
        for arm in ARMS:
            mine = [r for _, r in records if tasks[r["task"]].skill == skill and r["arm"] == arm]
            count = len(mine) or 1
            met, of = sums.get((skill, arm), (0, 0))
            out.append(
                f"| {skill} | {arm} | {met} of {of} | "
                f"{sum(skill in r['skills_loaded'] + r['skills_opened'] for r in mine)} of "
                f"{len(mine)} | {sum(bool(r['standards_opened']) for r in mine)} | "
                f"{sum(r['profiler'] for r in mine)} | "
                f"{sum(r['cost_usd'] or 0 for r in mine):.2f} USD | "
                f"{sum(r['seconds'] for r in mine) / count:.0f} | "
                f"{sum(r['turns'] or 0 for r in mine) / count:.0f} |")
    out.append("\nSeconds and turns are the average of one run.\n\n## Each run\n")
    for place, record in records:
        if place not in graded:
            out.append(f"- {place.name}: stopped at the {record['ended']}, not graded")
            continue
        answer, values = graded[place]
        missed = [c for c, met in answer.items() if not met]
        numbers = "".join(f", {k}: {v}" for k, v in values.items())
        out.append(f"- {place.name}: missed {', '.join(missed) or 'nothing'}{numbers}, "
                   f"{record['cost_usd'] or 0:.2f} USD, {record['seconds']} s")
    failures = args.folder / "failed.jsonl"
    if failures.is_file():
        lost = [json.loads(x) for x in failures.read_text("utf-8").splitlines()]
        out.append(f"\nFailed attempts: {len(lost)}, "
                   f"{sum(x['cost_usd'] or 0 for x in lost):.2f} USD.")
    out.append("\nLook at the files of each missed criterion before you believe it. A few runs "
               "show only large differences.")
    print("\n".join(out))
    return 0


def cmd_check(args):
    tasks, run = all_tasks(args.task), runner(args.wall)
    problems = [p for task in tasks.values() for p in check_task(task, run)]
    for problem in problems:
        print(f"error: {problem}", file=sys.stderr)
    print(f"tasks: {f'{len(problems)} errors' if problems else 'ok'} ({len(tasks)} checked)")
    return 1 if problems else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--wall", choices=("bubblewrap", "container"), default="bubblewrap",
                        help="what keeps programs of an agent in (default: bubblewrap)")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="are the tasks fair? costs nothing")
    check.add_argument("--task", action="append")
    run = commands.add_parser("run", help="start the agents; costs money")
    run.add_argument("--task", action="append", help="only this task; can stand several times")
    run.add_argument("--out", type=Path, required=True, help="folder for the results")
    run.add_argument("--runs", type=int, default=3, help="for each task and group")
    run.add_argument("--model", default="claude-opus-5-6")
    run.add_argument("--budget", type=float, default=3, help="limit of one run in USD")
    run.add_argument("--parallel", type=int, default=3)
    run.add_argument("--dry-run", action="store_true")
    probe = commands.add_parser("probe", help="does the sandbox hold? one short call")
    probe.add_argument("--out", type=Path, required=True)
    probe.add_argument("--model", default="claude-opus-5-6")
    for one in (run, probe):
        one.add_argument("--hide", type=Path, action="append", default=[], metavar="FOLDER",
                         help="also hide this folder from the agent; can stand several times")
    report = commands.add_parser("report", help="grade the results and print the report")
    report.add_argument("folder", type=Path)
    commands.add_parser("wall", help="say which wall works here")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    if args.wall == "bubblewrap":
        args.wall = find_wall()
        if args.command == "wall":
            print(args.wall or "none")
            return 0
        if not args.wall:
            raise SystemExit("bubblewrap does not work here; install it, or use --wall container "
                             "in a container that holds nothing an agent must not see")
    return {"check": cmd_check, "run": cmd_run, "probe": cmd_probe,
            "report": cmd_report}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
