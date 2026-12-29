#!/bin/sh
# The program with real files. Usage: cli.sh <program> <folder for the files>
set -eu
program=$1
folder=$2
file=$folder/tasks.txt
mkdir -p "$folder"
unset STARTER_APP_FILE

# Runs the program and expects this exit code and nothing on standard output.
fails_with() {
  want=$1
  shift
  code=0
  out=$("$program" "$@" 2>"$folder/stderr") || code=$?
  if [ "$code" -ne "$want" ] || [ -n "$out" ]; then
    echo "error: exit $code instead of $want: $(cat "$folder/stderr" "$file")" >&2
    exit 1
  fi
}

# The last line has no line break.
printf '%s\n' '2020-01-02T09:00:00Z Second' '2020-01-02T09:00:00Z Third' '2999-01-01T09:00:00Z Far' >"$file"
printf '2020-01-01T09:00:00Z First' >>"$file"
expected='2020-01-01T09:00:00Z  First
2020-01-02T09:00:00Z  Second
2020-01-02T09:00:00Z  Third'
[ "$("$program" "$file")" = "$expected" ]
[ "$(STARTER_APP_FILE=$file "$program")" = "$expected" ]

for bad in '2020-01-01T09:00:00 No zone' '2020-02-30T09:00:00Z No such day' '1577869200 A number' \
  "$(printf '2020-01-01T09:00:00Z a\033[31mb')" '2020-01-01T09:00:00Z ' '2020-01-01T09:00:00Z' 'text' ''; do
  printf '%s\n' "$bad" >"$file"
  fails_with 1 "$file"
  grep -q 'tasks.txt:1: needs' "$folder/stderr"
done

# The limits: 200 bytes for a title and 1000 tasks.
title=$(printf '%0200d' 0)
i=0
while [ "$i" -lt 1000 ]; do
  echo "2020-01-01T09:00:00Z $title"
  i=$((i + 1))
done >"$file"
[ "$("$program" "$file" | wc -l)" -eq 1000 ]
echo '2020-01-01T09:00:00Z One more' >>"$file"
fails_with 1 "$file"
echo "2020-01-01T09:00:00Z ${title}0" >"$file"
fails_with 1 "$file"

: >"$file"
out=$("$program" "$file")
[ -z "$out" ]
fails_with 1 "$folder/none.txt"
grep -q 'none.txt' "$folder/stderr"
fails_with 2
fails_with 2 one two
STARTER_APP_FILE='' fails_with 2
