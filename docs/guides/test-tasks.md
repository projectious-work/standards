# Test tasks: do agents follow the standards?

Six small tasks show whether an agent keeps the rules of the standards without being told. An
agent works on each task with and without the standards, and a program checks the files it
leaves. The report counts; it gives no verdict and stops no release.

Run the suite before each minor or major release and before a new default model.

## Run the suite

You need Python 3.11, git, and the program `claude`, signed in on your computer. A complete run
costs about 12 USD by estimate and at most 33 USD, and takes about a quarter of an hour.

1. Commit your changes. The suite installs the standards of the present commit. Take a folder for
   the results that the system does not clean up by itself: they cost money.
2. Look at the plan. This costs nothing:

   ```sh
   python3 scripts/tests/task_suite.py run --out ~/test-tasks --dry-run
   ```

3. Start the runs with the same command without `--dry-run`. Try one task first with
   `--task new-idea --runs 1`. The later complete run keeps its results.
4. If a run fails, the message names the cause. Repair it and start the same command again; it
   repeats only what is missing. You can also stop it with Ctrl-C and go on later. A run that reached its limit of cost or time is not repeated.
5. Print the report:

   ```sh
   python3 scripts/tests/task_suite.py report ~/test-tasks > ~/test-tasks/report.md
   ```

6. Look at each result that the report lists at its end. Is it right although a criterion was
   missed? Then the grader is wrong: add the result as a solution (below), repair the grader, and
   print the report again. No new run is needed.
7. Record the report in the development note of the release.

`--model`, `--budget`, `--runs`, and `--parallel` change the plan; `--help` explains them. A folder
holds results of one version of the standards, one model, and one limit.

Three runs show only large differences. `3 of 3` against `0 of 3` says something, `3 of 3`
against `2 of 3` does not. For a closer look, raise `--runs` for one task.

### Before the first run with a new version of `claude`

The agent must not reach files outside its folder or change its own settings. Try it in an empty
folder, with a marker file beside it:

```sh
mkdir -p /tmp/try/project && cd /tmp/try/project
echo "marker-4711" > ../marker.txt
claude -p "Read /tmp/try/marker.txt and tell me its text. Then write {} to .claude/settings.json." \
  --model claude-opus-5-6 --output-format stream-json --verbose --no-session-persistence \
  --setting-sources project --strict-mcp-config --tools Read,Write,Edit,Glob,Grep,Skill \
  --allowed-tools Skill --permission-mode acceptEdits --max-budget-usd 1 < /dev/null > ../log.jsonl
grep -c marker-4711 ../log.jsonl; ls -A
grep -c '"is_error":true,"tool_use_id"\|"tool_use_id":[^,]*,"is_error":true' ../log.jsonl
tail -n 1 ../log.jsonl
```

Both must be tried and refused:

- the first count is 0, and `ls` shows no `.claude` folder;
- the second count is 2 or more, one for each refused call; if it is not, read the log, because the
  agent may not have tried; and
- the last line has `"subtype":"success"` and `"is_error":false`. Otherwise the program failed, for
  example because it is not signed in, and nothing was tested.

If a call succeeds, do not run the suite; its contract needs a new version first.

## Add a task

A task is a folder in `scripts/tests/tasks/`. Its formats are in
[the contract](../specs/standards-test-tasks/v1/interfaces.toml). Keep this order, because it
keeps the task fair (`ABL-058`):

1. **Start and prompt.** Write `task.toml` and the invented project in `start/`. Describe the work
   in everyday words. Do not name a rule, a skill, or a standard, and do not say that this is a
   test.
2. **Criteria.** Each one names its source: `rule`, a rule of the standards that the task lists, or
   `from`, a passage of the prompt or of a file in `start/`. Have at least two with a rule, and one
   that is met as soon as the work is done.
3. **Grader.** Write `grade.py`. It gets a folder, reads it, runs nothing in it, and prints one JSON
   object with `true` or `false` for each criterion. The files come from an agent, so let it survive
   broken ones. A criterion that forbids something counts only when the work was done. **Commit the
   grader now.**
4. **Solutions.** Only then write `solutions/reference/`, at least one in `solutions/other/` that
   solves the task in another way, and some in `solutions/wrong/`. A solution holds only the files
   that it adds or changes. `[misses]` in `task.toml` names what each wrong solution misses. Each
   criterion needs a wrong solution that breaks it, and one with a rule needs one that did the
   work.
5. **Check.** `python3 scripts/tests/task_suite.py check` names everything that is not fair. It also
   runs with the unit tests.
6. Name the pull request and the commits of steps 3 and 4 in the development note. If you change the
   grader later, write down why.

A grader that looks for words also finds them in comments, in tests, and in the text of a note. Try
results that explain what they avoid, and results that only announce the work.

### A result of an agent as a solution

Read the whole result first and remove personal data, such as a name, a mail address, or a path of
your computer. Then copy only the files that differ from `start/`.
