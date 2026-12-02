#!/bin/sh
set -eu

ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)"
HARNESS="$ROOT/tooling/chavess"
DB="$ROOT/.chavess/state.sqlite"

if [ ! -f "$HARNESS/package.json" ] || [ ! -f "$HARNESS/cli/src/index.ts" ]; then
  echo "Optional Chavess source is missing from tooling/chavess."
  echo "Continue development without Chavess, or restore the vendored source."
  exit 1
fi

cd "$HARNESS"
corepack pnpm install --frozen-lockfile
corepack pnpm chavess --db "$DB" init \
  --cwd "$ROOT" \
  --name "Napse Platform" \
  --description "Local-first agent framework and desktop control plane"
corepack pnpm chavess --db "$DB" audit --cwd "$ROOT" --json
