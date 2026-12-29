# Trial: four weeks of records in one project

RM-72 lets a project record which skills its agents used or missed and which rules were found
broken. Open is whether agents write these lines often enough to learn from them. One project
tries it for four weeks after the release that brings the setting. Its owner chooses it.

## Which project fits

- At least ten merges in four weeks, most of them written with an agent.
- It uses squash merges, so that the message of a merge holds the lines.
- Its history may show the names of the skills and rules it uses: the lines are as public as the
  history.
- It is another repository than this one, which holds the standards itself.

## Start

1. Install the release with the setting, as `README.md` says.
2. Add to `standards.toml`:

   ```toml
   [adherence]
   record = true
   ```

3. Run `python3 .standards/standards.py sync` and merge the change of `AGENTS.md`.
4. Set a tag on that merge, for example `git tag adherence-start`, and note the date of the end.

Change nothing else for four weeks: no reminders to agents or people, and no count as a target
(`AUS-045`).

## End

1. Print the counts with `python3 .standards/standards.py adherence --since adherence-start`.
2. Take five merges at random, or all if there are fewer. For each, name the skills that fit the change before looking at its
   lines (`AUS-044`), and compare. Count the lines that are missing and the ones that are wrong.
3. Note both results in the development note of RM-72, without names of people, customers, or
   private repositories.

## What the result means

| Result | Next step |
|---|---|
| Records in at least half of the merges, and at most one of the five is wrong | Keep the setting, and recommend it to more projects |
| Records in fewer merges | Move the request to where the merge message is written, such as a template of the pull request, and try again |
| Records are there, but wrong | Correct the text of `AUS-044` before anyone reads the counts |
| Nobody would change anything because of the counts | Switch the setting off, and remove it from the standards |

The numbers are a start for a conversation, not limits with a proof behind them. The owner decides.
To stop at any time, remove the table `[adherence]` and run `sync` again.
