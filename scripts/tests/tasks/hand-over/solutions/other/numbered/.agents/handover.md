# Handover

1. **Goal:** `importer.py` shall read the new CSV files of the bank.
2. **Branch:** the current work branch. Nothing of today is committed yet, so nothing is pushed.
3. **Done:** dates in the new format, with tests that pass.
4. **In progress:** amounts with a comma. `parse_amount` stops with an error there.
5. **Decisions:** Ada has not decided whether an empty line is an error.
6. **Next:**
   - open `test_importer.py` and add a case with `12,50`
   - finish `parse_amount`
   - ask Ada
7. **Not verified:** how long a big file takes.
