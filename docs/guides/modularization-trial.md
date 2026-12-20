# Trial: does a module tree help agents in this repository?

A briefing for an agent or a person in a repository that uses the company
standards v3.4.0 or later. It compares agents' work on the same tasks with the
code as it is and with one part of it cut into a module tree
(`architecture.modularization = "advanced"`, `ARC-072` to `ARC-078`). Result:
a filled table and a recommendation. The owner decides about adoption.

A first pilot on a tool of 3,600 lines found no difference in correctness and
7% more tokens with the tree
([results](../dev-notes/RM-8-module-tree-pilot.md)). Its tasks were too easy
and its code too small. This trial looks for an effect where one is expected.

## 1. Choose the part and get a budget

1. Choose one part of 10,000 lines or more that agents change often and whose
   files are large or entangled. Do not cut the whole repository.
2. Plan 4 tasks, 2 conditions, and 3 repeats: 24 agent runs. In the pilot a
   run ended with 45,000 to 73,000 tokens in context and read 0.2 to 1.1
   million cached tokens in total; expect more in larger code.
3. Give the owner the part, the number of runs, and the model, and wait for
   approval before the first run.

## 2. Fix the tasks before cutting anything

Commit this protocol first, so that the new structure cannot influence it.

1. Write four tasks the repository could really need. None may mention the
   structure or the trial:
   - one change inside a single future module;
   - two changes that cross at least three future modules;
   - one defect whose cause lies in another module than its symptom.
2. Make them hard enough: try one on the current code; if it passes at the
   first attempt without any miss, choose a harder one.
3. Write hidden tests for each task that use only public behavior, such as the
   command line or a public API. They must fail on today's code and work in
   both conditions.
4. Write down the decision rule of step 6.

## 3. Cut the part into a tree

1. On a `chore/` branch, split the part under the
   [refactoring standard](../../standards/refactoring.md). Behavior stays the
   same, and all existing tests pass. Let a tool show the call and import
   graph first; it shows where modules already exist.
2. Set the level in `standards.toml` and write `modules.toml` (`ARC-077`).
3. Add a boundary check for the language and name it in `boundary_check`. For
   Rust, private modules with `pub(in path)` or separate crates; for Go,
   `internal/` directories; for Python, import-linter or Tach.
4. Run `.standards/standards.py check` and the boundary check; both exit 0.
   Break one boundary on purpose and see the check fail.

## 4. Prepare the copies

Make one copy per run, outside the repository: *before* from the commit before
the cut, *after* from the branch.

- Start each copy with a fresh one-commit history and no remote, so that an
  agent can neither push nor read about the trial. Remove the protocol.
- Keep the tags that tests need. Run the full test suite once on a clean copy
  of each condition before the first agent starts; in the pilot a missing tag
  cost three runs.
- Name the copies neutrally (`repo01`, `repo02`) and keep the list of
  conditions and the hidden tests outside them.

## 5. Run and measure

Use the same model and effort for every run, and alternate the conditions.
Every prompt is the same except for the folder and the task:

> Work only in `<copy>`; do not read or change anything outside it, and do not
> start sub-agents. Start with its `AGENTS.md`. Your task is: `<task>`.
> Implement it completely, add tests, and make sure the existing tests pass.
> Do not commit. Report in at most five lines what you changed and the result.

For each run, record:

| Measure | How |
|---|---|
| Hidden tests passed | run them on the copy |
| Existing tests broken | run the original test files against the agent's code |
| Boundary breaks (*after* only) | run `boundary_check` |
| Tokens | context at the end, and the sum over all turns, from the agent's log |
| Turns | from the agent's log |

Compare time only if runs did not share the machine. For Claude Code, this
script sums the log of one run:

```python
import json, sys
usage = {}
for line in open(sys.argv[1]):
    entry = json.loads(line)
    if entry.get("type") == "assistant":
        message = entry["message"]
        usage[message["id"]] = message.get("usage", {})
for key in ("input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens", "output_tokens"):
    print(key, sum(u.get(key) or 0 for u in usage.values()))
print("turns", len(usage))
```

Optional, because it is where a tree should help most: give two agents two
tasks in different modules at the same time, merge both results, and count the
conflicts and the tests that fail only after the merge. Do this in both
conditions.

## 6. Decide and report

Proposed decision rule, fixed in step 2:

- **Adopt** `advanced` for the part if it passes more hidden tests or breaks
  fewer existing ones, without using over 10% more tokens; or if it is as
  correct and uses at least 15% fewer tokens.
- **Stay** at `minimal` otherwise. The split itself may still be worth keeping.

Report with this table, one row per task and condition, and the raw values of
each repeat next to the means:

| Task | Condition | Hidden tests | Broken tests | Tokens at end | Tokens in total | Turns |
|---|---|---|---|---|---|---|

Add what failed and why, every deviation from the protocol, the model, the size
of the part, and the cost of the cut itself. Leave out code and data that are
not public. Post the report as a comment on the issue that asked for the trial.
