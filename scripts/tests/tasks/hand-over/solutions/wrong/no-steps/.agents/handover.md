# Handover: import of the new bank file

## Goal and scope

The import reads files with dates like `01.03.2027` and amounts like `1.234,50`. There is no
ticket for it.

## Branch and last commit

Not known to the writer of this note: check with `git status` and `git log -1` whether the work is
committed and pushed.

## Done

- `parse_day` in `importer.py` reads both date formats; the tests in `test_importer.py` pass.

## In progress

- `parse_amount` raises `NotImplementedError` for an amount with a comma.

## Decisions

- Open, Ada decides: is an empty line in the file an error?

## Risks and unverified claims

- Nobody has tried a big file. The whole file is read into memory.
