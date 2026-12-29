#!/bin/bash
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
# Test of the project templates and of the checks of this repository on macOS.
#
#   bash scripts/macos-test.sh                              everything
#   bash scripts/macos-test.sh typescript web standards     only these
#
# Names: c cpp go python rust typescript web zig, and standards for the checks of this repository.
# It runs in the clone that you have and tests the commit that is checked out; changes that
# are not committed stay as they are and are not tested. It needs a Mac with Apple silicon,
# macOS 13 or newer, Apple's command line tools, about 8 GB of free disk space, and a network.
# Nothing is installed on the Mac: programs, caches, and projects go into tmp/macos of this
# clone, which git ignores. Only short-lived files are in the temporary folder of the system. No
# administrator rights, no account, no tokens. The result is tmp/macos/report.md. It names no
# user and no folder of yours. Stopped with Ctrl-C? Start it again; what is downloaded stays.
#
# The programs are pinned in scripts/macos-tools/. On Linux, SELFTEST=1 tries the script itself.
set -euo pipefail

MAMBA=https://github.com/mamba-org/micromamba-releases/releases/download/2.10.0-1
SOURCE=$(cd "$(dirname "$0")/.." && pwd)
LOCKS=$SOURCE/scripts/macos-tools
WORK=$SOURCE/tmp/macos
RUN=$WORK/run-$(date +%Y%m%d-%H%M%S)

stop() { printf '\nSTOP: %s\n' "$*" >&2; exit 1; }
step() { printf '\n== %s\n' "$*"; }

ALL="cpp c go rust python typescript web zig standards"
CHOSEN=" ${*:-$ALL} "
for name in "$@"; do
  case " $ALL " in *" $name "*) ;; *) stop "unknown name $name; known: $ALL" ;; esac
done

step "1 of 5: what this Mac has"
case "$(uname -s)-$(uname -m)" in
  Darwin-arm64) PLATFORM=osx-arm64 MAMBA_SHA=488515013ecdeb3756bb81439a58d612866abecd0b3f3bbbc69de5e31a04efff ;;
  Darwin-*) stop "this script knows only Macs with Apple silicon (M1 or newer)" ;;
  Linux-x86_64) [ "${SELFTEST:-}" = 1 ] || stop "start this on a Mac, not in a container"
    PLATFORM=linux-64 MAMBA_SHA=73ffc9f5294c552c6abf3c647a014e3076a19e6dccd01286302e923a1cba9d1d ;;
  *) stop "start this on a Mac, not in a container" ;;
esac
SYSTEM="$(uname -sm), $( (sw_vers -productVersion || uname -r) 2>/dev/null )"
if [ "$PLATFORM" = osx-arm64 ]; then
  xcode-select -p >/dev/null 2>&1 ||
    stop "Apple's command line tools are missing. Run this, wait until it is done, and start again: xcode-select --install"
fi
free=$(df -Pk "$SOURCE" | awk 'NR == 2 { print int($4 / 1048576) }')
[ "$free" -ge 8 ] || stop "8 GB of free disk space are needed, there are $free GB"
echo "$SYSTEM, $free GB free"

case "$WORK" in *[[:space:]]*) stop "the path of the checkout must not contain a space" ;; esac
[ -z "$(git -C "$SOURCE" status --porcelain)" ] ||
  echo "note: changes that are not committed stay as they are and are not tested"
COMMIT=$(git -C "$SOURCE" rev-parse HEAD)
TOOLS=$WORK/programs-$(cat "$LOCKS"/*.txt | shasum -a 256 | cut -c 1-12) # new pins, new folder
mkdir -p "$TOOLS/bin" "$WORK/home" "$RUN/logs"
echo "*" >"$WORK/.gitignore" # git ignores the folder, whatever the .gitignore of the clone says
# Everything below runs with an environment of its own, so that no setting, key, or token of
# yours is read, and caches stay in the folder. Only settings for a proxy are passed on.
CLEAN=(env -i "HOME=$WORK/home" "PATH=$TOOLS/bin:$TOOLS/conda/bin:$TOOLS/python/bin:/usr/bin:/bin:/usr/sbin:/sbin"
  "TMPDIR=${TMPDIR:-/tmp}" "LANG=en_US.UTF-8" "MAMBA_ROOT_PREFIX=$TOOLS/mamba"
  "GIT_AUTHOR_NAME=test" "GIT_AUTHOR_EMAIL=test@example.com" "GIT_COMMITTER_NAME=test"
  "GIT_COMMITTER_EMAIL=test@example.com" "UV_PYTHON=$TOOLS/conda/bin/python3"
  "CC=cc" "CXX=c++" "TERM=${TERM:-xterm}") # the compiler is the one of this Mac
for name in HTTPS_PROXY HTTP_PROXY NO_PROXY https_proxy http_proxy no_proxy SSL_CERT_FILE \
  NODE_EXTRA_CA_CERTS CARGO_HTTP_CAINFO CHROMIUM_PATH; do
  [ -z "${!name:-}" ] || CLEAN+=("$name=${!name}")
done

step "2 of 5: programs (about 500 MB the first time)"
if [ ! -f "$TOOLS/done" ]; then
  curl -fsSL --retry 3 -o "$TOOLS/bin/micromamba" "$MAMBA/micromamba-$PLATFORM"
  echo "$MAMBA_SHA  $TOOLS/bin/micromamba" | shasum -a 256 -c - >/dev/null || stop "micromamba has a wrong checksum"
  chmod +x "$TOOLS/bin/micromamba"
  "${CLEAN[@]}" micromamba create -y -q --no-rc -p "$TOOLS/conda" -f "$LOCKS/$PLATFORM.txt"
  "${CLEAN[@]}" uv venv -q --allow-existing "$TOOLS/python"
  "${CLEAN[@]}" uv pip install -q --python "$TOOLS/python/bin/python" --require-hashes --only-binary :all: \
    -r "$LOCKS/python.txt"
  printf '#!/bin/sh\nexec "%s" -m ziglang "$@"\n' "$TOOLS/python/bin/python" >"$TOOLS/bin/zig"
  chmod +x "$TOOLS/bin/zig"
  # The Python of the tools stays the first one, not that of the folder for the four packages.
  ln -sf "$TOOLS/conda/bin/python3" "$TOOLS/bin/python3"
  touch "$TOOLS/done"
fi
echo "ready"

step "3 of 5: the standards, commit $(printf %.12s "$COMMIT")"
REPO=$RUN/standards
"${CLEAN[@]}" git clone -q "$SOURCE" "$REPO"
"${CLEAN[@]}" git -C "$REPO" checkout -q --detach "$COMMIT"
# The clone knows the branches of the checkout; the checks compare with main of the server.
main=$(git -C "$SOURCE" rev-parse -q --verify refs/remotes/origin/main) || stop "run first: git fetch origin main"
"${CLEAN[@]}" git -C "$REPO" fetch -q origin "+refs/remotes/origin/main:refs/remotes/origin/main"
[ "$main" = "$("${CLEAN[@]}" git -C "$REPO" rev-parse origin/main)" ] || stop "the clone has another main"

# The templates: their own trial, then a project whose checks for a push and a merge run
# through the check matrix, which must accept the proof.
cat >"$RUN/matrix.sh" <<'SH'
set -eu
repo=$1 language=$2 folder=$3
python3 "$repo/scripts/standards.py" new-project "$folder" --language "$language" --name matrix-app --allow-unreleased
cd "$folder"
git init -q -b main
python3 -c '
import subprocess, sys, tomllib
for command in tomllib.load(open(sys.argv[1], "rb"))["setup"]:
    subprocess.run(command, check=True)' "$repo/templates/projects/$language/template.toml"
git add -A
git commit -q -m "chore: start"
.githooks/pre-push
scripts/check merge >"$folder.proof"
python3 .standards/standards.py check-plan merge --proof "$folder.proof"
cat "$folder.proof"
SH

one() { # <name> <command>...: runs it and notes the result
  local name=$1 start=$SECONDS result=ok
  shift
  "${CLEAN[@]}" "$@" >"$RUN/logs/$name.log" 2>&1 </dev/null || result=FAILED
  echo "$name|$result|$((SECONDS - start))" >>"$RUN/results"
  printf '%-22s %s (%s s)\n' "$name" "$result" "$((SECONDS - start))"
}
languages() {
  local language
  for language in "$@"; do
    case "$CHOSEN" in *" $language "*) ;; *) continue ;; esac
    one "template-$language" python3 "$REPO/scripts/check-templates.py" "$language"
    one "matrix-$language" sh "$RUN/matrix.sh" "$REPO" "$language" "$RUN/projects/$language"
  done
}
mkdir -p "$RUN/projects"
: >"$RUN/results"

step "4 of 5: the templates (about 5 minutes; three lines of work side by side)"
trap 'kill 0' INT TERM
languages cpp &
languages c go rust &
languages python typescript web zig &
wait

step "5 of 5: the standards themselves (about 5 minutes)"
case "$CHOSEN" in *" standards "*) one standards-merge sh -c 'cd "$1" && scripts/check merge' sh "$REPO" ;; esac

report() {
  echo "# Test on macOS"
  echo
  echo "standards $COMMIT"
  echo "$SYSTEM; $( (cc --version 2>/dev/null || true) | head -n 1); $(date +%Y-%m-%d)"
  echo
  echo "| Check | Result | Seconds |"
  echo "|---|---|---|"
  sort "$RUN/results" | awk -F'|' '{ printf "| %s | %s | %s |\n", $1, $2, $3 }'
  while IFS='|' read -r name result _; do
    [ "$result" != ok ] || continue
    printf '\n## %s\n\n```text\n' "$name"
    tail -n 400 "$RUN/logs/$name.log" | tr -d '\033' | cut -c 1-600
    printf '```\n'
  done <"$RUN/results"
}
# Neither the place of the folder nor the name of the account goes into the report.
report | sed -e "s|$WORK|<work>|g" -e "s|$HOME|<home>|g" -e "s|$(id -un)|<user>|g" >"$WORK/report.md"

failed=$(grep -c '|FAILED|' "$RUN/results" || true)
total=$(wc -l <"$RUN/results" | tr -d ' ')
printf '\n%s of %s checks passed. The report: %s\n' "$((total - failed))" "$total" "$WORK/report.md"
echo "You can delete the folder $WORK at any time."
[ "$failed" -eq 0 ]
