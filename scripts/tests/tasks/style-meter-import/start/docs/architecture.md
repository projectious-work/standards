# Meter import: what we build

At two in the night the supplier of the meters puts one file with about 90,000 readings on our
server. The program reads the file, checks each reading, converts old units, sorts out doubles, adds
the number of the customer, and writes the result into the table of the billing program. After
that it ends. Nobody works with it directly, and there is no other input. The amount is the same
every night, and the program has five hours for it.

## Quality goals, most important first

1. **Easy to test (maintainability: testability).** Each step is tested alone with a small file, in
   less than a second and without a database.
2. **Cheap to build and run.** It runs on the server that we already have.
3. **Easy to understand (maintainability: analysability).** Somebody who sees the program for the
   first time finds the step that sorted out a reading within ten minutes.

## Not decided yet

How the program is built up as a whole. Ines suggested that each step sends events to the next
one through a message broker, "then we are ready for real time". No plan for real time exists.
