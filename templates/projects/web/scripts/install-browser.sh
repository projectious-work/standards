#!/bin/sh
# Downloads the browser for the tests, unless CHROMIUM_PATH names an installed Chromium.
set -eu
cd "$(dirname "$0")/.."
test -n "${CHROMIUM_PATH:-}" || pnpm exec playwright install chromium
