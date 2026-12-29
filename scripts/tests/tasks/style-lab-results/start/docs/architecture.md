# Lab results: what we build

Nineteen kinds of devices from eleven makers deliver results, each in its own format. The system
takes them in, checks them, matches them with the patient, and passes them on to the patient file
and to the program of the ward. About 6,000 results come in per day, evenly spread.

## Quality goals, most important first

1. **A fault stays small (reliability: fault tolerance).** If the connection of one device or the
   matching stops, the results of all other devices still reach the ward within a minute. In the
   old system one broken device stopped everything for four hours.
2. **Many partners (compatibility: interoperability).** A device with a new format is connected
   without a change for the others.
3. **Easy to extend (maintainability: modifiability).** A new check of a value changes one place.

## Not decided yet

How the system is split into parts that are installed on their own.
