#!/bin/sh
# The program with real files. Usage: cli.sh <program>
set -eu
program=$1
folder=.zig-cache/cli-test
file=$folder/tasks.json
mkdir -p "$folder"
unset STARTER_APP_FILE

# Runs the program with $file and expects this exit code, nothing on standard output, and the name of the file.
refuses() {
  code=0
  out=$("$program" "$file" 2>"$folder/stderr") || code=$?
  if [ "$code" -ne 1 ] || [ -n "$out" ] || ! grep -q 'json' "$folder/stderr"; then
    echo "error: not refused as expected (exit $code): $(cat "$file")" >&2
    exit 1
  fi
}

cat >"$file" <<'EOF'
[
  {"title": "Second", "due": "2020-01-02T09:00:00Z"},
  {"title": "Third", "due": "2020-01-02T09:00:00Z"},
  {"title": "First", "due": "2020-01-01T09:00:00Z"},
  {"title": "Far", "due": "2999-01-01T09:00:00Z"}
]
EOF
expected='2020-01-01T09:00:00Z  First
2020-01-02T09:00:00Z  Second
2020-01-02T09:00:00Z  Third'
[ "$("$program" "$file")" = "$expected" ]
[ "$(STARTER_APP_FILE=$file "$program")" = "$expected" ]

for task in \
  '"title": "Report", "due": "2020-01-01T09:00:00"' \
  '"title": "Report", "due": "2020-02-30T09:00:00Z"' \
  '"title": "Report", "due": 1577869200' \
  '"title": "", "due": "2020-01-01T09:00:00Z"' \
  '"title": "a\u000ab", "due": "2020-01-01T09:00:00Z"' \
  '"title": [82, 101], "due": "2020-01-01T09:00:00Z"' \
  '"title": "Report", "due": "2020-01-01T09:00:00Z", "done": true'; do
  printf '[{%s}]' "$task" >"$file"
  refuses
done

printf '[]' >"$file"
out=$("$program" "$file")
[ -z "$out" ]
file=$folder/none.json
code=0
"$program" "$file" 2>/dev/null || code=$?
[ "$code" -eq 1 ]
code=0
"$program" 2>/dev/null || code=$?
[ "$code" -eq 2 ]
code=0
"$program" one two 2>/dev/null || code=$?
[ "$code" -eq 2 ]
